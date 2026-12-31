# Project Progress

## Completed

- Set up PostgreSQL and Django to run together through Docker Compose.
- Confirmed the Compose setup is reproducible with `docker compose up`.
- Added the custom `accounts.User` model with customer, staff, and admin roles.
- Added the restaurant, opening-hours, dining-table, and reservation models with their initial database constraints.
- Added the restaurant API under `/api/restaurants/` and JWT token endpoints at `/api/token/` and `/api/token/refresh/`.
- Set up pytest with pytest-django and PostgreSQL as the test database.
- Added reservation creation and customer reservation listing endpoints.
- Reservation requests accept a restaurant, date, local booking time, party size, and idempotency key. The service calculates the end time from the restaurant's dining duration and stores aware UTC datetimes.
- Added a restaurant party-size limit; oversized requests return `400 Bad Request`.
- Removed the restaurant timezone field and both advance-booking limit fields. The project uses `Asia/Kolkata` as its timezone.
- Confirmed the full test suite passes after these changes.

## Current test coverage

- Customer is the default user role.
- Restaurant list returns existing records and an empty result when there are none.
- Restaurant detail returns the requested record; a missing record returns `404`.
- Table selection chooses a fitting table and rejects a booking when none is available.
- Reservation creation calculates UTC start and end times, supports idempotency, and rejects parties above the restaurant limit.
- PostgreSQL reservation overlap protection is configured with an exclusion constraint.

## Next

- Add a PostgreSQL-backed concurrency test proving that simultaneous attempts to book the same table and time produce exactly one active reservation.
- After that, continue Week 2 work on opening-hours and slot-interval validation, cancellation, and status transitions.
