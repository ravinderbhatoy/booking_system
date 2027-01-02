import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from restaurants.models import DiningTable, Restaurant
from accounts.models import User
from reservations.models import Reservation
from datetime import datetime
import uuid


@pytest.fixture
def restaurant(db):  # db is what allows interacting with database
    def create_restaurant(name="Sample Bistro", city="Ludhiana"):
        return Restaurant.objects.create(
            name=name,
            address="74 Street, South City",
            city=city,
            state="Punjab",
            postal_code="141003",
            phone="+01 3894023",
        )

    return create_restaurant


@pytest.fixture
def user(db):
    def create_user(
        username="test_user",
        password="test_password",
        email=None,
    ):
        # do use create_user to store hashed password
        # take more time so ignored here
        return User.objects.create(
            username=username,
            password=password,
            email=email or f"{username}@gmail.com",
        )
    return create_user


@pytest.fixture
def dining_table(db):
    def create_table(
        restaurant,
        zone="indoor",
        capacity=4,
        is_active=True,
    ):

        return DiningTable.objects.create(
            restaurant=restaurant,
            zone=zone,
            capacity=capacity,
            is_active=is_active,
        )

    return create_table


@pytest.fixture
def reservation(db):
    def create_reservation(
            user,
            table,
            party_size=4,
            # from 6:00 to 7:30
            starts_at=timezone.make_aware(datetime(2027, 1, 10, 18, 0)),
            ends_at=timezone.make_aware(datetime(2027, 1, 10, 19, 30)),
            idempotency_key=None
    ):
        if idempotency_key is None:
            idempotency_key = str(uuid.uuid4())
        return Reservation.objects.create(
            user=user,
            table=table,
            party_size=party_size,
            starts_at=starts_at,
            ends_at=ends_at,
            status=Reservation.Status.CONFIRMED,
            idempotency_key=idempotency_key
        )
    return create_reservation


@pytest.fixture
def api_client():
    return APIClient()
