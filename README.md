# webhook
docker start webhook-redis
docker exec webhook-redis redis-cli ping
celery -A config worker --loglevel=info --pool=solo

A Django REST API for managing webhook subscribers and events, with asynchronous delivery using Celery.

## API docs

- Swagger UI: `/api/docs/`
- OpenAPI schema: `/api/schema/`
- ReDoc: `/api/redoc/`

## Setup

Install dependencies from `requirements.txt`, configure a database and Redis broker, then run migrations and start the Django and Celery processes.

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
