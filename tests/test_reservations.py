import pytest
from restaurants.models import Restaurant, DiningTable
from reservations.services import find_table
from datetime import datetime
from django.utils import timezone


@pytest.mark.django_db
def test_find_free_table():
    restaurant = Restaurant.objects.create(
        name="Sample Bistro",
        address="74 Street, South City",
        city="Ludhiana",
        state="Punjab",
        postal_code="141003",
        phone="+01 3894023",
        timezone="Asia/Kolkata",
    )

    table1 = DiningTable.objects.create(
        restaurant=restaurant,
        zone='indoor',
        is_active=True,
        capacity=4
    )

    table2 = DiningTable.objects.create(
        restaurant=restaurant,
        zone='indoor',
        is_active=True,
        capacity=6
    )
    table1.save()
    table2.save()

    party_size = 4
    starts_at = timezone.make_aware(datetime(2027, 1, 10, 18, 0))
    ends_at = timezone.make_aware(datetime(2027, 1, 10, 19, 30))

    result = find_table(restaurant, party_size, starts_at, ends_at)
    assert result == table1
