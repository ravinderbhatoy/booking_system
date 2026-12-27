import pytest
from accounts.models import User

# Create your tests here.


@pytest.mark.django_db
def test_user_defaults_to_customer_role():
    user = User.objects.create(
        username="test_username",
        password="test_password"
    )
    assert user.role == User.Role.CUSTOMER
