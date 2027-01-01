import pytest
from datetime import date, datetime, time, timedelta, timezone as dt_timezone
from django.utils import timezone
from reservations.services import find_table, book_reservation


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
