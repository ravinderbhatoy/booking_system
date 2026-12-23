# Restaurant Booking System

A backend portfolio project for learning and demonstrating production-minded Django skills. The goal is to build a restaurant reservation API that can check availability and book tables without allowing overlapping active reservations, including when requests arrive concurrently.

This is intentionally a backend-focused project. Swagger/OpenAPI or Django REST Framework's browsable API is enough; a polished customer frontend is out of scope.

## Project goals

- Build a clear Django REST Framework API for restaurant reservations.
- Use PostgreSQL transactions and database constraints to prevent double-booking.
- Support table capacity, smallest-fitting-table selection, configurable dining duration, and restaurant-local opening hours.
- Add idempotent reservation creation, temporary holds, validated status changes, and role-based access.
- Use Redis and Celery for hold expiry and later caching/background work.
- Add tests for booking rules, concurrency, permissions, idempotency, and time zones.
- Document tradeoffs and provide a reproducible Docker development environment.

The project is being built in stages. Payment processing, maps, mobile apps, microservices, GraphQL, and a polished frontend are out of scope.

## Current progress

### Implemented

- Django project with Django REST Framework.
- PostgreSQL configuration in `config/settings.py`, read from `POSTGRES_*` environment variables.
- Docker Compose PostgreSQL service with a persistent volume and port `5432` exposed on localhost.
- Custom `accounts.User` model based on Django's `AbstractUser`, with customer, staff, and admin role choices.
- `Restaurant` model with UUID primary key, location/contact fields, timezone, booking limits, hold duration, and active status.
- `OpeningHours` model linked to a restaurant, with weekday/open/close fields.
- Initial migration files for the custom user, restaurant, and opening-hours models. These files exist; use `showmigrations` to verify whether they have been applied to your database.
- Restaurant API viewset and serializer.
- Basic pytest tests for the user role default, restaurant listing, and PostgreSQL connection.

The restaurant schema includes a combined index on `city` and `is_active`, plus checks for positive slot and dining durations, valid weekdays, and opening times before closing times. Opening-hour entries currently cannot span midnight.

### Still planned

- Table model and reservation model.
- Availability and reservation creation/cancellation endpoints.
- PostgreSQL exclusion constraint and transactional booking logic to prevent overlaps.
- JWT authentication and role/ownership permissions.
- Idempotency, reservation status transition validation, and hold expiry with Celery.
- Redis caching, broader tests (including concurrency), CI, deployment, and API documentation.
- A Compose service for running Django alongside PostgreSQL.

See [WEEK1_PROGRESS.md](WEEK1_PROGRESS.md) for the Week 1 work log.

## Technology

- Python 3.14+
- Django and Django REST Framework
- PostgreSQL (SQLite is not supported)
- Docker Compose
- pytest and pytest-django
- Planned: Redis, Celery, JWT authentication, GitHub Actions

## Local setup

Create a local `.env` file from the example:

```bash
cp .env.example .env
```

Set the PostgreSQL database, username, and password in `.env`. The `.env` file is ignored by Git. Compose reads it when starting PostgreSQL. Django reads the same values from the shell environment; load them in the shell before running Django commands:

```bash
set -a
source .env
set +a
```

Start PostgreSQL:

```bash
docker compose up -d db
```

Install project dependencies with `uv` (or activate an environment where the project dependencies are installed), then run Django commands:

```bash
uv sync
python manage.py check
python manage.py showmigrations
python manage.py migrate
```

`migrate` changes the database by applying unapplied migrations. Use `showmigrations` to inspect which migrations are applied first. Run tests with PostgreSQL configured:

```bash
uv run pytest
```

Stop the database container while preserving its named volume:

```bash
docker compose down
```

## API currently available

The current router exposes the restaurant viewset at `/restaurants/` (list, detail, and model viewset actions). Reservation and authentication endpoints are planned and not yet available. The API is not currently versioned under `/api/`.

## Design notes

The project prioritizes readable code and explainable design choices over adding infrastructure early. PostgreSQL is required because the reservation design depends on database-level concurrency protection. Keep schema changes paired with migrations and record notable decisions in `DECISIONS.md`.
