import pytest
from restaurants.models import Restaurant, DiningTable
from reservations.models import Reservation
from accounts.models import User
from datetime import date, datetime, time, timedelta, timezone as dt_timezone
from django.utils import timezone
from reservations.services import find_table, book_reservation
from rest_framework.test import APIClient


def create_test_restaurant():
    restaurant = Restaurant.objects.create(
        name="Sample Bistro",
        address="74 Street, South City",
        city="Ludhiana",
        state="Punjab",
        postal_code="141003",
        phone="+01 3894023",
    )
    return restaurant


def create_test_user(username='test_user', password='test_password'):
    user = User.objects.create(
        username=username,
        email="test@gmail.com",
        password=password
    )
    return user


def create_test_dining_table(restaurant, zone='indoor', capacity=4, is_active=True):
    table = DiningTable.objects.create(
        restaurant=restaurant,
        zone='indoor',
        is_active=is_active,
        capacity=capacity
    )
    return table


def create_test_reservation(user, table, starts_at, ends_at, party_size,
                            idempotency_key="test-key"):
    res = Reservation.objects.create(
        user=user,
        table=table,
        # from 6:00 to 7:30
        starts_at=starts_at,
        ends_at=ends_at,
        party_size=party_size,
        status=Reservation.Status.CONFIRMED,
        idempotency_key=idempotency_key
    )
    return res


@pytest.mark.django_db
def test_find_free_table():
    restaurant = create_test_restaurant()
    user = create_test_user()
    table1 = create_test_dining_table(restaurant)
    table2 = create_test_dining_table(restaurant, capacity=6)
    party_size = 4
    starts_at = timezone.make_aware(datetime(2027, 1, 10, 18, 0))
    ends_at = timezone.make_aware(datetime(2027, 1, 10, 19, 30))

    result = find_table(restaurant, party_size, starts_at, ends_at)
    assert result == table1

    create_test_reservation(user, table1, starts_at, ends_at, party_size)
    result = find_table(restaurant, party_size, starts_at, ends_at)
    assert result == table2

    create_test_reservation(user, table2, starts_at, ends_at, party_size,
                            idempotency_key='new-key')
    result = find_table(restaurant, party_size, starts_at, ends_at)
    assert result is None


@pytest.mark.django_db
def test_book_reservation():
    user = create_test_user()
    restaurant = create_test_restaurant()

    booking_date = date(2027, 1, 10)
    booking_time = time(18, 0)
    starts_at = datetime(2027, 1, 10, 12, 30, tzinfo=dt_timezone.utc)
    ends_at = starts_at + timedelta(minutes=restaurant.default_dining_minutes)
    party_size = 4
    table = create_test_dining_table(restaurant)
    table = find_table(restaurant, party_size, starts_at, ends_at)
    assert table is not None
    res = book_reservation(
        user,
        restaurant,
        party_size,
        booking_date,
        booking_time,
        idempotency_key='test_key',
    )
    assert res is not None
    assert res.starts_at == starts_at
    assert res.ends_at == ends_at
    # duplicate reservation check
    res2 = book_reservation(
        user,
        restaurant,
        party_size,
        booking_date,
        booking_time,
        idempotency_key='test_key',
    )
    assert res == res2

    # same table can be used for different time
    res3 = book_reservation(
        user,
        restaurant,
        party_size,
        booking_date,
        time(13, 0),
        idempotency_key='different-key',
    )
    assert res3 is not None
    assert res3.table == res2.table


@pytest.mark.django_db
def test_find_table_returns_none_when_all_tables_are_booked():
    restaurant = create_test_restaurant()
    user = create_test_user()
    booking_date = date(2027, 1, 10)
    booking_time = time(18, 0)
    starts_at = datetime(2027, 1, 10, 12, 30, tzinfo=dt_timezone.utc)
    party_size = 4
    ends_at = starts_at + timedelta(minutes=restaurant.default_dining_minutes)
    table1 = create_test_dining_table(restaurant)
    # there is only one table
    table1 = find_table(restaurant, party_size, starts_at, ends_at)
    assert table1 is not None
    # that table get's booked
    reservation = book_reservation(
        user,
        restaurant,
        party_size,
        booking_date,
        booking_time,
        'test-key',
    )
    assert reservation is not None
    # no other table is left
    table2 = find_table(restaurant, party_size, starts_at, ends_at)
    assert table2 is None

    # when no table is left for reservation returns None
    reservation = book_reservation(
        user,
        restaurant,
        party_size,
        booking_date,
        booking_time,
        'test-key2',
    )
    assert reservation is None


@pytest.mark.django_db
def test_reject_party_size_above_restaurant_limit():
    restaurant = create_test_restaurant()
    user = create_test_user()
    client = APIClient()
    client.force_authenticate(user=user)

    response = client.post(
        '/api/reservations/',
        {
            "restaurant": str(restaurant.pk),
            "date": "2027-01-10",
            "time": "18:00",
            "party_size": restaurant.max_party_size + 1,
            "idempotency_key": 'max-party-size-key'
        },
        format="json",
    )
    assert response.status_code == 400
    assert "party_size" in response.json()
