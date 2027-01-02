import pytest
from datetime import date, datetime, time, timedelta, timezone as dt_timezone
from django.utils import timezone
from reservations.services import find_table, book_reservation
from reservations import services
from reservations.models import Reservation

from django.db import close_old_connections
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

"""
@ monkeypatch is a built-in fixture provided by pytest.
It allows you to temporarily modify or replace things during a test.
For example, you can temporarily:
Replace a function with another function. (This is what we are doing)
"""


@pytest.mark.django_db(transaction=True)
def test_concurrent_booking_same_table(
    user,
    restaurant,
    dining_table,
    monkeypatch,
):
    # Arrange: create test data
    r = restaurant()

    table = dining_table(
        restaurant=r,
        capacity=4,
    )

    user1 = user(username="alice")
    user2 = user(username="bob")

    barrier = Barrier(2)

    # Keep a reference to the original function
    real_find_table = services.find_table

    # Synchronize both availability checks
    def synchronized_find_table(*args, **kwargs):
        selected_table = real_find_table(*args, **kwargs)

        barrier.wait(timeout=10)

        return selected_table

    # Replace find_table inside the services module
    monkeypatch.setattr(
        services,
        "find_table",
        synchronized_find_table,
    )

    # Each worker executes one booking request
    def make_booking(booking_user, key):
        close_old_connections()

        try:
            return services.book_reservation(
                user=booking_user,
                restaurant=r,
                party_size=2,
                booking_date=date(2027, 1, 5),
                booking_time=time(18, 0),
                idempotency_key=key,
            )
        finally:
            close_old_connections()

    # Run both requests concurrently
    with ThreadPoolExecutor(max_workers=2) as executor:

        future1 = executor.submit(
            make_booking, user1, "booking-alice"
        )

        future2 = executor.submit(
            make_booking, user2, "booking-bob"
        )

        result1 = future1.result(timeout=20)
        result2 = future2.result(timeout=20)

    # Assert: exactly one booking succeeded
    results = [result1, result2]

    assert sum(result is not None for result in results) == 1

    assert sum(result is None for result in results) == 1

    # Assert: only one active reservation exists
    active_reservations = Reservation.objects.filter(
        table=table,
        status__in=Reservation.ACTIVE_STATUSES,
    )

    assert active_reservations.count() == 1


@pytest.mark.django_db
def test_find_free_table(restaurant, user, dining_table, reservation):
    _restaurant = restaurant()
    test_user = user()
    table1 = dining_table(_restaurant)
    table2 = dining_table(_restaurant, capacity=6)
    party_size = 4
    starts_at = timezone.make_aware(datetime(2027, 1, 10, 18, 0))
    ends_at = timezone.make_aware(datetime(2027, 1, 10, 19, 30))

    result = find_table(_restaurant, party_size, starts_at, ends_at)
    assert result == table1

    reservation(test_user, table1, starts_at, ends_at, party_size)
    result = find_table(_restaurant, party_size, starts_at, ends_at)
    assert result == table2

    reservation(test_user, table2, starts_at, ends_at, party_size,
                idempotency_key='new-key')
    result = find_table(_restaurant, party_size, starts_at, ends_at)
    assert result is None


@pytest.mark.django_db
def test_book_reservation(restaurant, user, dining_table):
    test_user = user()
    _restaurant = restaurant()

    booking_date = date(2027, 1, 10)
    booking_time = time(18, 0)
    starts_at = datetime(2027, 1, 10, 12, 30, tzinfo=dt_timezone.utc)
    ends_at = starts_at + timedelta(minutes=_restaurant.default_dining_minutes)
    party_size = 4
    table = dining_table(_restaurant)
    table = find_table(_restaurant, party_size, starts_at, ends_at)
    assert table is not None
    res = book_reservation(
        test_user,
        _restaurant,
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
        test_user,
        _restaurant,
        party_size,
        booking_date,
        booking_time,
        idempotency_key='test_key',
    )
    assert res == res2

    # same table can be used for different time
    res3 = book_reservation(
        test_user,
        _restaurant,
        party_size,
        booking_date,
        time(13, 0),
        idempotency_key='different-key',
    )
    assert res3 is not None
    assert res3.table == res2.table


@pytest.mark.django_db
def test_find_table_returns_none_when_all_tables_are_booked(restaurant, user, dining_table):
    _restaurant = restaurant()
    test_user = user()
    booking_date = date(2027, 1, 10)
    booking_time = time(18, 0)
    starts_at = datetime(2027, 1, 10, 12, 30, tzinfo=dt_timezone.utc)
    party_size = 4
    ends_at = starts_at + timedelta(minutes=_restaurant.default_dining_minutes)
    table1 = dining_table(_restaurant)
    # there is only one table
    table1 = find_table(_restaurant, party_size, starts_at, ends_at)
    assert table1 is not None
    # that table get's booked
    reservation = book_reservation(
        test_user,
        _restaurant,
        party_size,
        booking_date,
        booking_time,
        'test-key',
    )
    assert reservation is not None
    # no other table is left
    table2 = find_table(_restaurant, party_size, starts_at, ends_at)
    assert table2 is None

    # when no table is left for reservation returns None
    reservation = book_reservation(
        test_user,
        _restaurant,
        party_size,
        booking_date,
        booking_time,
        'test-key2',
    )
    assert reservation is None


@pytest.mark.django_db
def test_reject_party_size_above_restaurant_limit(restaurant, user, api_client):
    _restaurant = restaurant()
    test_user = user()
    api_client.force_authenticate(user=test_user)

    response = api_client.post(
        '/api/reservations/',
        {
            "restaurant": str(_restaurant.pk),
            "date": "2027-01-10",
            "time": "18:00",
            "party_size": _restaurant.max_party_size + 1,
            "idempotency_key": 'max-party-size-key'
        },
        format="json",
    )
    assert response.status_code == 400
    assert "party_size" in response.json()
