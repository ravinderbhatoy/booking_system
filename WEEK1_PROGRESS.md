# Week 1 Progress

## Completed

- Set up PostgreSQL and Django to run together through Docker Compose.
- Confirmed the Compose setup is reproducible with `docker compose up`.
- Added the custom `accounts.User` model with customer, staff, and admin roles.
- Added the restaurant, opening-hours, dining-table, and reservation models with their initial database constraints.
- Applied all current migrations; there are no migrations left to apply.
- Added the restaurant API under `/api/restaurants/` and JWT token endpoints at `/api/token/` and `/api/token/refresh/`.
- Set up pytest with pytest-django and PostgreSQL as the test database.
- Confirmed the full test suite passes.

## Current test coverage

- Customer is the default user role.
- Restaurant list returns existing records and an empty result when there are none.
- Restaurant detail returns the requested record; a missing record returns `404`.
- PostgreSQL is configured and accepts a test query.

## Next: Week 2

- Design the reservation creation flow in a service layer.
- Add transactional checks for table capacity, opening hours, and reservation time overlap.
- Add tests for successful booking, rejected overlaps, idempotency, and cancellation.
- Add a concurrency test to confirm that two requests cannot reserve the same table and time.
