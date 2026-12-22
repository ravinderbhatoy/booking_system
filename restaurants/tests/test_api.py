import pytest
from rest_framework.test import APIClient
from restaurants.models import Restaurant


@pytest.mark.django_db
def test_restaurante_list_includes_existing_restaurant():
    restaurant = Restaurant.objects.create(name="Sample Bistro")
    response = APIClient().get('/restaurants/')
    assert response.status_code == 200
    payload = response.json()  # or response.data
    assert payload["results"][0]["name"] == restaurant.name
