# Webhook Delivery Service

A service that receives events from other apps, delivers them to subscriber URLs in the background, retries failures, and records every delivery attempt. Failed events can be replayed from a dashboard.

## Features
- Background delivery with Celery and Redis, so the API replies immediately
- Retries with exponential backoff (5, 10, 20 seconds) for timeouts, connection errors, 5xx, 408 and 429
- HMAC-SHA256 signed requests (`X-Webhook-Signature`) so receivers can verify the sender
- Idempotency keys, so a repeated request doesn't create a duplicate event
- Failed-event list and replay endpoint
- JWT authentication, and subscriber secrets shown only once
- SSRF protection that blocks private and internal subscriber URLs
- React dashboard: events, failed list with Replay, and stats
- Automated tests and GitHub Actions CI
- Docker Compose with PostgreSQL

## Architecture
```
Sender app -> Django API -> PostgreSQL (saves event)
                  |
                  v
               Redis queue -> Celery worker -> Subscriber URL (signed request)
                                   |
                                   v
                          PostgreSQL (saves each attempt)

React dashboard -> Django API (JWT)
```

1. `POST /api/events/` saves the event and queues a task, then replies `201`.
2. The worker creates one delivery task per subscriber.
3. Each task sends the event with a signature and saves a `DeliveryAttempt`.
4. Temporary failures are retried up to 3 times.
5. Failed events can be replayed with `POST /api/events/<id>/replay/`.

## Tech stack
Python, Django, Django REST Framework, Celery, Redis, PostgreSQL, React (Vite), TanStack Query, Docker Compose, GitHub Actions.

## Run it
```bash
docker compose up --build
docker compose exec web python manage.py createsuperuser
```
- API docs: http://127.0.0.1:8000/api/docs/
- Dashboard: http://localhost:5173

Local testing uses `receiver.py`, a small server that verifies signatures. Set its `SECRET` to the secret shown when you create a subscriber, and use `http://host.docker.internal:9000/` as the subscriber URL.

## Run the tests
```bash
python manage.py test
```

## Delivery guarantees and limits
- **At-least-once delivery.** A retry can send the same event twice if a reply is lost, so receivers should use the `X-Webhook-Event-Id` header to ignore duplicates. Exactly-once delivery isn't provided.
- Event creation is idempotent when an `idempotency_key` is sent.
- Replay resends to all subscribers.
- The SSRF check doesn't pin the resolved IP, so DNS rebinding is not fully covered.
- Dashboard tokens are stored in `localStorage`.
- Dashboard status is per event, not per subscriber.

## Future work
Per-subscriber replay, automatic token refresh, secret rotation, rate limiting, deployment.

## API docs

- Swagger UI: `/api/docs/`
- OpenAPI schema: `/api/schema/`
- ReDoc: `/api/redoc/`

## JWT authentication

Create a Django user (for example, with `python manage.py createsuperuser`), then request an access and refresh token:

```http
POST /api/token/
Content-Type: application/json

{"username": "your-username", "password": "your-password"}
```

Use the returned access token on API requests:

```http
Authorization: Bearer <access-token>
```

When the access token expires, send the refresh token to `POST /api/token/refresh/`:

```json
{"refresh": "<refresh-token>"}
```

All webhook API endpoints require a valid access token. The token obtain and refresh endpoints remain public so users can authenticate and renew tokens.
