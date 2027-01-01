import pytest
from accounts.models import User

# Create your tests here.


@pytest.mark.django_db
def test_user_defaults_to_customer_role(user):
    test_user = user()
    assert test_user.role == User.Role.CUSTOMER
