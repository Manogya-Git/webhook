# webhook

A Django REST API for managing webhook subscribers and events, with asynchronous delivery using Celery.

## API docs

- Swagger UI: `/api/docs/`
- OpenAPI schema: `/api/schema/`
- ReDoc: `/api/redoc/`

## Setup

Install dependencies from `requirements.txt`, configure a database and Redis broker, then run migrations and start the Django and Celery processes.
