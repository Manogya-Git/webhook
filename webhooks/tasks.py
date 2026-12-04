from celery import shared_task
from .models import Event, Subscriber
from .services import deliver_to_subscriber


@shared_task
def deliver_event_task(event_id):
    for subscriber in Subscriber.objects.all():
        deliver_to_subscriber_task.delay(event_id, subscriber.id)


@shared_task(bind=True, max_retries=3)
def deliver_to_subscriber_task(self, event_id, subscriber_id):
    event = Event.objects.get(id=event_id)
    subscriber = Subscriber.objects.get(id=subscriber_id)

    attempt = deliver_to_subscriber(event, subscriber)

    if attempt.success:
        return

    if attempt.error.startswith("Blocked"):
        return  # an unsafe URL won't become safe by retrying

    code = attempt.status_code
    should_retry = code is None or code >= 500 or code in (408, 429)

    if should_retry and self.request.retries < self.max_retries:
        delay = 5 * (2 ** self.request.retries)  # 5, 10, 20 seconds
        raise self.retry(countdown=delay)