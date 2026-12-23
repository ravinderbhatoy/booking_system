# AGENTS.md

Guidance for any AI assistant (Claude, Copilot, Cursor, ChatGPT, etc.) working in this repository. Read this fully before suggesting or writing code.

---

## 1. What this project is

A **restaurant table reservation backend API**.

- Customers check availability and book a table for a date, time and party size.
- Restaurant staff view and manage reservations for their restaurant.
- The system must never double-book a table, even under concurrent requests.

This is a **backend-focused** project. The frontend is minimal on purpose (Swagger/OpenAPI docs or the DRF browsable API is enough).

## 2. Why we are building it (read this, it changes how you should help)

This is a **career-portfolio and learning project** for a fresher backend developer (Python/Django). It is not a startup product.

The goals, in priority order:

1. **Demonstrate production-minded backend skills**: concurrency control, transactions, indexing, caching, background jobs, testing, deployment.
2. **Give the developer real, explainable interview stories** (e.g. "how did you prevent double-booking?").
3. **Ship a finished, deployed, well-documented project** in roughly 6 weeks.       

### What this means for you (the AI)

- **Explain the reasoning**, not just the code. For every non-trivial design choice, say what the alternatives were and why this one was chosen.
- **The developer must be able to explain every line.** Prefer clear, simple code over clever code. If you use an advanced feature (exclusion constraints, `select_for_update`, custom managers), add a short comment explaining why it is needed.
- **Do not over-engineer.** No microservices, no extra frameworks, no speculative abstractions. Scope creep is the main risk to this project.
- **Ask before adding a new dependency**, and say what problem it solves.
- **Tell the truth about tradeoffs and mistakes.** If something in the design is weak, say so.
- When asked to fix a bug, explain the root cause so the developer learns from it.

## 3. Tech stack

| Layer | Choice | Notes |
|---|---|---|
| Language | Python 3.14+ | Type hints encouraged |
| Framework | Django + Django REST Framework | One framework; do not mix in FastAPI here |
| Database | PostgreSQL | Required (uses range types and exclusion constraints). Never SQLite |
| Cache / broker | Redis | Caching and Celery broker |
| Background jobs | Celery + Celery beat | Hold expiry, notifications |
| Auth | JWT (e.g. `djangorestframework-simplejwt`) | Role-based permissions |
| Testing | pytest + pytest-django + factory_boy | |
| Containers | Docker + docker compose | Dev environment must run with one command |
| CI | GitHub Actions | Lint + tests on every push |
| Deploy | One cloud provider (Azure or AWS) | Decided later |

## 4. Domain rules (business logic that must always hold)

1. **A table cannot have two overlapping active reservations.** Enforce this at the **database level** (Postgres exclusion constraint on table + time range) *and* in application logic inside a transaction.
2. **Reservation time is a range** (`start`, `end`), where `end = start + dining duration` (configurable per restaurant).
3. **Party size must fit the table capacity.** When choosing a table automatically, pick the **smallest table that fits**.
4. **Holds expire.** A reservation can be `held` temporarily; if not confirmed within the hold window, a Celery task releases it.
5. **Creating a reservation is idempotent** via an idempotency key. A retried request must not create a duplicate.
6. **Status transitions are validated**: `held -> confirmed -> completed` or `cancelled` / `no_show`. Invalid transitions must be rejected.
7. **Store all datetimes in UTC.** Convert to the restaurant's timezone only for display and for opening-hours checks.
8. **Permissions:** customers see only their own reservations; staff see only their own restaurant's reservations; admins see everything.

## 5. Core data model (starting point, may evolve)

- `Restaurant`: name, timezone, opening hours, slot length, default dining duration
- `Table`: restaurant, capacity, optional zone
- `Reservation`: table, user, party_size, start, end, status, idempotency_key, timestamps
- `User` (custom user model from day one) with a role: customer, staff, admin
- `WaitlistEntry` (stretch goal)

Any schema change needs a migration, and the reason for it should be recorded in `DECISIONS.md`.

## 6. Planned endpoints

- `GET  /api/restaurants/{id}/availability/?date=&party_size=`
- `POST /api/reservations/` (idempotent)
- `GET  /api/reservations/` (own reservations)
- `PATCH /api/reservations/{id}/cancel/`
- Staff: `GET /api/restaurants/{id}/reservations/?date=` and status updates
- Auth: token obtain/refresh endpoints

Version the API under `/api/` (add `/v1/` if versioning is introduced).

## 7. Scope

**In scope:** single-restaurant flow first, then multi-restaurant; availability search; booking; cancellation; staff views; holds and expiry; caching; load testing; deployment; documentation.

**Out of scope (do not build unless explicitly asked):** real payment processing, polished frontend, maps, mobile apps, microservices, GraphQL.

**Stretch goals (only after core is done and tested):** waitlist with auto-promotion on cancellation, email/SMS notifications, simple analytics (peak hours, occupancy).

## 8. Code conventions

- Follow PEP 8. Format with `black`, lint with `ruff`, sort imports with `isort` (or ruff's equivalent).
- Use type hints on new functions.
- Keep views thin: business logic goes in `services.py` (or model methods), not in views or serializers.
- Use `select_related` / `prefetch_related` deliberately; watch for N+1 queries.
- Wrap multi-step writes in `transaction.atomic()`.
- Use `select_for_update()` for operations that check-then-write on shared rows.
- Settings are environment-driven (no secrets in the repo). Use `.env` locally and provide `.env.example`.
- Meaningful names; small functions; docstrings for service functions explaining the business rule.
- Suggested layout: one Django app per domain area (e.g. `accounts`, `restaurants`, `reservations`).

## 9. Testing requirements

- Every new service function and endpoint needs tests.
- **Required test categories:**
  - Happy path booking and cancellation
  - Capacity and overlap rejection
  - **Concurrency test:** parallel requests for the same table and time must result in exactly one success
  - Hold expiry (Celery task)
  - Idempotency (same key sent twice)
  - Permission checks (customer vs staff vs admin)
  - Timezone edge cases
- Run tests with: `pytest`
- Do not mark work as done if tests are failing or missing.

## 10. Common commands

Update these once the project is scaffolded.

```bash
docker compose up --build        # start app, Postgres, Redis, Celery worker/beat
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web pytest
docker compose exec web ruff check .
docker compose exec web black .
```

## 11. Definition of done (per feature)

- [ ] Code works and follows the conventions above
- [ ] Migrations created and reviewed
- [ ] Tests written and passing (including edge cases)
- [ ] Linting and formatting pass
- [ ] Docs updated (README / API docs / `DECISIONS.md` if a design choice was made)
- [ ] The developer can explain how and why it works

## 12. Documentation to maintain

- `README.md`: overview, architecture sketch, setup steps, API summary, scaling notes, tradeoffs
- `DECISIONS.md`: a running log of design decisions (date, context, options considered, choice, reason)
- API docs: auto-generated OpenAPI (e.g. `drf-spectacular`)

## 13. Milestone plan (about 6 weeks)

| Week | Focus |
|---|---|
| 1 | Schema design, Postgres, custom user and auth, core endpoints, pytest set up, Docker compose |
| 2 | Booking logic with transactions, exclusion constraint, concurrency tests |
| 3 | Celery + Redis for hold expiry; caching on availability endpoint |
| 4 | Load testing, query optimisation, record before/after numbers |
| 5 | CI pipeline, cloud deployment, logging, health-check endpoint |
| 6 | README, architecture diagram, tradeoffs, scaling notes, mock interview prep |

## 14. Things to avoid

- Do not use SQLite for anything, including tests.
- Do not store local-time datetimes or naive datetimes.
- Do not put business logic in views, serializers or signals.
- Do not silently change the schema, dependencies or project structure.
- Do not generate large amounts of code the developer has not asked for or cannot explain.
- Do not invent facts about libraries. If unsure of an API, say so and point to the official documentation.

## 15. How to respond when asked for help

1. Restate the goal in one line to confirm understanding.
2. Propose the approach and mention one alternative with its tradeoff.
3. Provide the code, kept minimal and commented where non-obvious.
4. Provide or update the relevant tests.
5. Note anything that should be added to `DECISIONS.md`.
