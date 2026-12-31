# Docker Compose development setup

Docker Compose starts the Django app and PostgreSQL together. The Compose setup has been confirmed to start both services with `docker compose up`.

## Start the app

Create `.env` from the example once and set the PostgreSQL values described in [POSTGRESQL.md](POSTGRESQL.md):

```bash
cp .env.example .env
```

Build the web image and start both services:

```bash
docker compose up --build
```
**--build tells the docker to start/create a fresh image instead of creating a new one**

The Django development server is available at `http://localhost:8000/`. PostgreSQL is exposed on `localhost:5432`; the Django container connects to the database using the Compose service name `db`.

## Useful commands

Run Django management commands and tests in the web container:

```bash
docker compose exec web uv run --no-sync python manage.py check
docker compose exec web uv run --no-sync python manage.py showmigrations
docker compose exec web uv run --no-sync python manage.py migrate
docker compose exec web uv run --no-sync pytest
```

View service logs or stop the services:

```bash
docker compose logs -f web
docker compose logs -f db
docker compose down
```

PostgreSQL data is stored in the named `postgres_data` volume, so stopping the containers does not remove the database.
