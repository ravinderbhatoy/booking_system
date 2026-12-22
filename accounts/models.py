from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.


class User(AbstractUser):

    class Role(models.TextChoices):
        # CUS ->  Actual values stored in db
        # Customer -> Human readable
        CUSTOMER = "CUS", "Customer"
        STAFF = "STF", "Staff"
        ADMIN = "ADM", "Admin"

    role = models.CharField(
        max_length=3,
        choices=Role.choices,
        default=Role.CUSTOMER
    )
