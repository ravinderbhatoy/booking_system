# PostgreSQL configuration

The project uses PostgreSQL for development and tests. SQLite is not supported because reservation overlap protection depends on PostgreSQL range types and exclusion constraints.

The Compose services read these variables from `.env`:

| Variable | Purpose |
| --- | --- |
| `POSTGRES_DB` | Database name |
| `POSTGRES_USER` | Database username |
| `POSTGRES_PASSWORD` | Database password |

Copy `.env.example` to `.env` and set local values. Do not commit `.env`; it is ignored by Git. Django also reads `POSTGRES_HOST` and `POSTGRES_PORT`. Compose sets these for the web service (`db` and `5432`).

To run Django directly on the host, export the variables from `.env` before running management commands:

```bash
set -a
source .env
set +a
uv run python manage.py check
uv run pytest
```

The current project migrations are applied, with no migrations pending.
