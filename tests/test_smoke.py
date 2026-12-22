import pytest
from django.db import connection
from accounts.models import User


@pytest.mark.django_db
def test_active_database_config(capsys):
    cfg = connection.settings_dict
    print("\nENGINE:", cfg.get("ENGINE"))
    print("NAME:", cfg.get("NAME"))
    print("HOST:", cfg.get("HOST"))
    print("PORT:", cfg.get("PORT"))
    assert "postgresql" in cfg.get("ENGINE", "")


@pytest.mark.django_db
def test_postgres_connection():
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        assert cursor.fetchone() == (1,)
