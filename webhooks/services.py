import hashlib
import hmac
import json
import requests
from .models import DeliveryAttempt
from .url_safety import check_url, UnsafeURL


def deliver_to_subscriber(event, subscriber):
    body = {
        "id": event.id,
        "event_type": event.event_type,
        "payload": event.payload,
    }
    raw_body = json.dumps(body).encode()
    signature = hmac.new(
        subscriber.secret.encode(), raw_body, hashlib.sha256
    ).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Signature": signature,
        "X-Webhook-Event-Id": str(event.id),
    }

    status_code = None
    success = False
    error = ""

    try:
        check_url(subscriber.url)
        response = requests.post(
            subscriber.url, data=raw_body, headers=headers,
            timeout=10, allow_redirects=False
        )
        status_code = response.status_code
        success = 200 <= status_code < 300
        if not success:
            error = f"Receiver returned {status_code}"
    except UnsafeURL as e:
        error = f"Blocked: {e}"
    except requests.RequestException as e:
        error = str(e)

    return DeliveryAttempt.objects.create(
        event=event,
        subscriber=subscriber,
        success=success,
        status_code=status_code,
        error=error,
    )