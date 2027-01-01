import pytest
from uuid import uuid4


@pytest.mark.django_db
def test_restaurante_list_includes_existing_restaurant(restaurant, api_client):
    _restaurant = restaurant()
    response = api_client.get('/api/restaurants/')
    assert response.status_code == 200
    api_restaurant = response.json()['results'][0]  # or response.data
    fields = ["name", "address", "slug", "city", "state", "postal_code",
              "phone", "slot_interval_minutes", "default_dining_minutes", "max_party_size",
              "hold_minutes", "is_active"]

    assert api_restaurant["url"].endswith(
        f'/api/restaurants/{_restaurant.pk}/'
    )
    # autocreated slug
    assert api_restaurant['slug'] == "sample-bistro"
    for field in fields:
        assert api_restaurant[field] == getattr(_restaurant, field)


@pytest.mark.django_db
def test_restaurant_detail(restaurant, api_client):
    restaurant = restaurant()
    response = api_client.get(f"/api/restaurants/{restaurant.pk}/")
    assert response.status_code == 200

    api_restaurant = response.json()
    assert api_restaurant["name"] == restaurant.name


@pytest.mark.django_db
def test_restaurant_not_found(api_client):
    pk = uuid4()
    response = api_client.get(f"/api/restaurants/{pk}/")
    assert response.status_code == 404


@pytest.mark.django_db
def test_no_restaurants(api_client):
    response = api_client.get("/api/restaurants/")
    assert response.status_code == 200
    assert response.json()['results'] == []
