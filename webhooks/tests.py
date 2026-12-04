import hashlib
import hmac
from unittest.mock import Mock, patch

import requests
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APITestCase

from .models import DeliveryAttempt, Event, Subscriber
from .services import deliver_to_subscriber


class AuthTests(APITestCase):
    def test_requires_login(self):
        response = self.client.get("/api/subscribers/")
        self.assertEqual(response.status_code, 401)


class ApiTestBase(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="tester", password="pass12345")
        self.client.force_authenticate(user=user)


class SubscriberApiTests(ApiTestBase):
    @override_settings(ALLOW_PRIVATE_WEBHOOK_URLS=True)
    def test_secret_shown_once(self):
        created = self.client.post(
            "/api/subscribers/",
            {"name": "A", "url": "http://127.0.0.1:9000/"},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        self.assertIn("secret", created.json())

        listed = self.client.get("/api/subscribers/")
        self.assertEqual(listed.status_code, 200)
        self.assertNotIn("secret", listed.json()[0])

    @override_settings(ALLOW_PRIVATE_WEBHOOK_URLS=False)
    def test_blocks_private_url(self):
        response = self.client.post(
            "/api/subscribers/",
            {"name": "Bad", "url": "http://127.0.0.1:9000/"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    @override_settings(ALLOW_PRIVATE_WEBHOOK_URLS=False)
    def test_blocks_wrong_scheme(self):
        response = self.client.post(
            "/api/subscribers/",
            {"name": "Bad", "url": "ftp://example.com/"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)


class EventApiTests(ApiTestBase):
    @patch("webhooks.views.deliver_event_task")
    def test_idempotency_key(self, mock_task):
        body = {
            "event_type": "payment.completed",
            "payload": {"payment_id": 1},
            "idempotency_key": "payment-1",
        }
        first = self.client.post("/api/events/", body, format="json")
        second = self.client.post("/api/events/", body, format="json")

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json()["id"], second.json()["id"])
        self.assertEqual(Event.objects.count(), 1)
        mock_task.delay.assert_called_once()

    @patch("webhooks.views.deliver_event_task")
    def test_replay_queues_delivery(self, mock_task):
        event = Event.objects.create(event_type="x", payload={})
        response = self.client.post(f"/api/events/{event.id}/replay/")

        self.assertEqual(response.status_code, 202)
        mock_task.delay.assert_called_once_with(event.id)

    def test_replay_unknown_event(self):
        response = self.client.post("/api/events/9999/replay/")
        self.assertEqual(response.status_code, 404)

    def test_failed_list(self):
        sub = Subscriber.objects.create(name="s", url="http://127.0.0.1:9000/")
        failed = Event.objects.create(event_type="failed", payload={})
        ok = Event.objects.create(event_type="ok", payload={})
        DeliveryAttempt.objects.create(event=failed, subscriber=sub, success=False, status_code=500)
        DeliveryAttempt.objects.create(event=ok, subscriber=sub, success=True, status_code=200)

        response = self.client.get("/api/events/failed/")
        ids = [e["id"] for e in response.json()]

        self.assertIn(failed.id, ids)
        self.assertNotIn(ok.id, ids)


@override_settings(ALLOW_PRIVATE_WEBHOOK_URLS=True)
class DeliveryTests(TestCase):
    def setUp(self):
        self.sub = Subscriber.objects.create(name="s", url="http://127.0.0.1:9000/")
        self.event = Event.objects.create(event_type="x", payload={"a": 1})

    @patch("webhooks.services.requests.post")
    def test_success_is_recorded(self, mock_post):
        mock_post.return_value = Mock(status_code=200)
        attempt = deliver_to_subscriber(self.event, self.sub)

        self.assertTrue(attempt.success)
        self.assertEqual(attempt.status_code, 200)

    @patch("webhooks.services.requests.post")
    def test_server_error_is_recorded(self, mock_post):
        mock_post.return_value = Mock(status_code=500)
        attempt = deliver_to_subscriber(self.event, self.sub)

        self.assertFalse(attempt.success)
        self.assertEqual(attempt.status_code, 500)

    @patch("webhooks.services.requests.post")
    def test_connection_error_is_recorded(self, mock_post):
        mock_post.side_effect = requests.ConnectionError("boom")
        attempt = deliver_to_subscriber(self.event, self.sub)

        self.assertFalse(attempt.success)
        self.assertIsNone(attempt.status_code)
        self.assertIn("boom", attempt.error)

    @patch("webhooks.services.requests.post")
    def test_signature_is_valid(self, mock_post):
        mock_post.return_value = Mock(status_code=200)
        deliver_to_subscriber(self.event, self.sub)

        kwargs = mock_post.call_args.kwargs
        expected = hmac.new(
            self.sub.secret.encode(), kwargs["data"], hashlib.sha256
        ).hexdigest()

        self.assertEqual(kwargs["headers"]["X-Webhook-Signature"], expected)

    @override_settings(ALLOW_PRIVATE_WEBHOOK_URLS=False)
    @patch("webhooks.services.requests.post")
    def test_blocked_url_is_not_called(self, mock_post):
        attempt = deliver_to_subscriber(self.event, self.sub)

        mock_post.assert_not_called()
        self.assertFalse(attempt.success)
        self.assertTrue(attempt.error.startswith("Blocked"))