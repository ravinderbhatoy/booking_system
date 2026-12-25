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

- Django 6.1+ project with Django REST Framework (`PageNumberPagination`, page size `10`) and `django.contrib.postgres` enabled.
- Three domain apps registered in `INSTALLED_APPS`: `accounts`, `restaurants`, and `reservations`.
- PostgreSQL configuration in `config/settings.py`, read from `POSTGRES_*` environment variables (UTC enabled via `USE_TZ = True`).
- Docker setup with:
  - `Dockerfile` using `python:3.14-slim` and `uv sync --frozen`.
  - `.dockerignore` excluding `.git`, `.env`, `.venv`, caches, and pytest artifacts.
  - `compose.yaml` defining both `db` (PostgreSQL with a persistent volume on port `5432`) and `web` (Django dev server on port `8000` with bind mount and separate `django_venv` volume).
- Custom `accounts.User` model based on Django's `AbstractUser`, with `CUS` (Customer), `STF` (Staff), and `ADM` (Admin) role choices, registered in Django Admin with `UserAdmin`.
- `restaurants` models and migrations (`0001`–`0003`):
  - `Restaurant`: UUID primary key, location/contact fields, `slug` (auto-generated from `name` on save), IANA `timezone` validator, booking rules (`min_advance_minutes`, `max_advance_days`, `slot_interval_minutes`, `default_dining_minutes`, `max_party_size`, `hold_minutes`), `is_active`, and timestamps. Includes a composite index on `(city, is_active)` and positive-value check constraints for slot interval and default dining minutes.
  - `OpeningHours`: linked to `Restaurant` with `weekday` (`0`–`6`), `opens_at`, and `closes_at`. Enforces valid weekdays, `closes_at > opens_at` (no overnight shifts yet), and unique `(restaurant, weekday, opens_at)`.
  - `DiningTable`: linked to `Restaurant` with `capacity`, optional `zone` (`indoor` / `outdoor`), `is_active`, and a `capacity > 0` check constraint.
- `reservations` app and initial migration (`0001_initial`):
  - Enables PostgreSQL `btree_gist` extension via `BtreeGistExtension`.
  - `Reservation`: UUID primary key, `PROTECT` foreign keys to `DiningTable` and `AUTH_USER_MODEL`, `party_size`, `starts_at`, `ends_at`, `status` (`held`, `confirmed`, `cancelled`, `completed`, `no_show`), nullable `hold_expires_at`, `idempotency_key`, and timestamps.
  - Database constraints on `Reservation`:
    - `reservation_ends_after_start` (`ends_at > starts_at`)
    - `reservation_party_size_positive` (`party_size > 0`)
    - `unique_idempotency_key_per_user` (unique `(user, idempotency_key)`)
    - `no_overlapping_active_reservations` (`ExclusionConstraint` using a custom `TsTzRange` / `TSTZRANGE` expression with half-open `[)` bounds on `table` and time range, restricted to `status IN ('held', 'confirmed')`).
- Restaurant API viewset (`RestaurantViewSet`) and `HyperlinkedModelSerializer` exposed at `/api/restaurants/`, with list and detail routes.
- JWT token obtain and refresh endpoints at `/api/token/` and `/api/token/refresh/`.
- Pytest coverage for the customer role default, restaurant list and detail responses, missing restaurant IDs, and PostgreSQL configuration/connectivity.
- The current migrations are applied, with no migrations pending. The full test suite passes in the development environment.

### Still planned

- Booking service layer (`services.py`) with transactional logic, smallest-fitting-table selection, and opening-hours/advance-window checks.
- Availability, reservation creation (idempotent), listing, cancellation, and staff management endpoints (and `reservations/views.py` is currently a stub).
- Reservation API endpoints and JWT role/ownership permissions.
- Reservation status transition validation and hold expiry with Celery + Celery beat.
- Redis caching for availability queries.
- Environment-driven Django settings (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` are currently local dev defaults in `config/settings.py`).
- Django Admin registration for `DiningTable`, `OpeningHours`, and `Reservation`.
- Broader pytest coverage: `DiningTable` and `Reservation` constraints, booking/cancellation flows, concurrency, hold expiry, idempotency, permissions, and time zones.
- OpenAPI documentation (`drf-spectacular`), GitHub Actions CI, and deployment.
- `DECISIONS.md` to track schema and architecture decisions.

See [WEEK1_PROGRESS.md](WEEK1_PROGRESS.md) for the Week 1 work log, [DOCKER.md](DOCKER.md) for Docker notes, and [POSTGRESQL.md](POSTGRESQL.md) for database environment variable notes.

## Project structure

```text
.
├── accounts/       # Custom User model with role choices
├── config/         # Django settings, URLs, WSGI/ASGI
├── reservations/   # Reservation model, TSTZRANGE exclusion constraint, migration
├── restaurants/    # Restaurant, OpeningHours, DiningTable models and DRF viewset
├── tests/          # Smoke tests for PostgreSQL configuration and connectivity
├── accounts/tests.py
├── restaurants/tests/ # Restaurant API tests
├── Dockerfile      # Python 3.14 + uv image for Django
├── compose.yaml    # PostgreSQL (db) and Django (web) services
├── pyproject.toml  # Dependencies (uv) and pytest configuration
└── uv.lock         # Locked dependency versions
```

## Technology

- Python 3.14+ (managed with `uv`)
- Django 6.1+ and Django REST Framework
- PostgreSQL with `btree_gist` extension and `TSTZRANGE` exclusion constraints (SQLite is not supported)
- Docker and Docker Compose
- pytest and pytest-django
- Planned: Redis, Celery + Celery beat, JWT authentication (`djangorestframework-simplejwt`), `drf-spectacular`, GitHub Actions

## Local setup

Create a local `.env` file from the example:

```bash
cp .env.example .env
```

Review `.env` and set `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` (note: remove any non-`KEY=VALUE` comment/header line from `.env` before sourcing it in your shell). The `.env` file is ignored by Git.

### Option 1: Run everything with Docker Compose

```bash
docker compose up --build
docker compose exec web uv run --no-sync python manage.py showmigrations
docker compose exec web uv run --no-sync python manage.py migrate
docker compose exec web uv run --no-sync pytest
```

The API is available at `http://localhost:8000/`.

### Option 2: Run PostgreSQL in Docker and Django locally

Load `.env` into your shell so Django can read the `POSTGRES_*` variables:

```bash
set -a
source .env
set +a
```

Start only PostgreSQL:

```bash
docker compose up -d db
```

Install project dependencies with `uv`, then run Django commands:

```bash
uv sync
uv run python manage.py check
uv run python manage.py showmigrations
uv run python manage.py migrate
```

`migrate` changes the database by applying unapplied migrations. Use `showmigrations` to inspect which migrations are applied first. Run tests with PostgreSQL configured:

```bash
uv run pytest
```

Stop containers while preserving named volumes (`postgres_data`, `django_venv`):

```bash
docker compose down
```

## API currently available

The `RestaurantViewSet` is registered under `/api/restaurants/`; the list response is paginated at 10 items per page. JWT token endpoints are available at `/api/token/` and `/api/token/refresh/`. Django Admin is available at `/admin/`. Reservation booking and availability endpoints remain planned.

## Design notes

The project prioritizes readable code and explainable design choices over adding infrastructure early.

- **Database-level double-booking protection:** `Reservation` enforces `no_overlapping_active_reservations` using a PostgreSQL `ExclusionConstraint` over `(table, TSTZRANGE(starts_at, ends_at, '[)'))` for `held` and `confirmed` rows. Half-open `[)` intervals allow back-to-back bookings (e.g. `18:00–19:30` and `19:30–21:00`) without treating the shared boundary as an overlap. `btree_gist` is required so PostgreSQL can combine equality (`=`) on the foreign key with range overlap (`&&`) in a single GiST index.
- **PostgreSQL required:** SQLite does not support `TSTZRANGE` or exclusion constraints, so PostgreSQL is used for both development and tests.
- **Migrations and decision log:** Keep schema changes paired with migrations and record notable decisions in `DECISIONS.md` (to be added).
