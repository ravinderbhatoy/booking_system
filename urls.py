import pytest
from rest_framework.test import APIClient
from restaurants.models import Restaurant
from uuid import uuid4


@pytest.mark.django_db
def test_restaurante_list_includes_existing_restaurant():
    restaurant = Restaurant.objects.create(
        name="Sample Bistro",
        address="74 Street, South City",
        city="Ludhiana",
        state="Punjab",
        postal_code="141003",
        phone="+01 3894023",
        timezone="Asia/Kolkata",
    )
    response = APIClient().get('/api/restaurants/')
    assert response.status_code == 200
    api_restaurant = response.json()['results'][0]  # or response.data
    fields = ["name", "address", "slug", "city", "state", "postal_code",
              "phone", "timezone", "min_advance_minutes", "max_advance_days",
              "slot_interval_minutes", "default_dining_minutes", "max_party_size",
              "hold_minutes", "is_active"]

    assert api_restaurant["url"].endswith(
        f'/api/restaurants/{restaurant.pk}/'
    )
    # autocreated slug
    assert api_restaurant['slug'] == "sample-bistro"
    for field in fields:
        assert api_restaurant[field] == getattr(restaurant, field)


@pytest.mark.django_db
def test_restaurant_detail():
    restaurant = Restaurant.objects.create(
        name="Test restaurant",
        address="Test address",
        city="Ludhiana",
        state="Punjab",
        postal_code="141003",
        timezone="Asia/Kolkata",
    )
    response = APIClient().get(f"/api/restaurants/{restaurant.pk}/")
    assert response.status_code == 200

    api_restaurant = response.json()
    assert api_restaurant["name"] == restaurant.name


def test_restaurant_not_found():
    pk = uuid4()
    response = APIClient().get(f"/api/restaurants/{pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_no_restaurants():
    response = APIClient().get("/api/restaurants/")
    assert response.status_code == 200
    assert response.json()['results'] == []
