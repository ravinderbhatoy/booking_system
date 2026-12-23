from zoneinfo import available_timezones
from django.db import models
from django.core.exceptions import ValidationError
from django.utils.text import slugify
import uuid

# Create your models here.


def validate_timezone(value):
    if value not in available_timezones():
        raise ValidationError(f"Unknown timezone {value}")


class DiningTable(models.Model):
    class Zone(models.TextChoices):
        INDOOR = "indoor", "Indoor"
        OUTDOOR = "outdoor", "Outdoor"

    restaurant = models.ForeignKey(
        'Restaurant', on_delete=models.CASCADE, related_name="tables"
    )
    capacity = models.PositiveSmallIntegerField()
    zone = models.CharField(max_length=30, choices=Zone.choices, blank=True)  # indoor or outdoor
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity__gt=0), name="table_capacity_positive"
            ),
        ]

    def __str__(self):
        return f"{self.restaurant.name}: {self.capacity}-seater #{self.pk}"


class OpeningHours(models.Model):
    restaurant = models.ForeignKey(
        'Restaurant', on_delete=models.CASCADE, related_name="opening_hours"
    )
    weekday = models.PositiveSmallIntegerField()  # 0 = monday ... 6 = sunday
    opens_at = models.TimeField()
    closes_at = models.TimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(weekday__gte=0, weekday__lte=6),
                name="opening_hours_weekday_valid",),

            models.CheckConstraint(
                condition=models.Q(closes_at__gt=models.F("opens_at")),
                name="opening_hours_closes_after_opens",),

            models.UniqueConstraint(
                fields=["restaurant", "weekday", "opens_at"],
                name="opening_hours_unique_shift",
            )
        ]
        # how results will be ordered when queried
        ordering = ["weekday", "opens_at"]

    def __str__(self):
        return f"{self.restaurant.name}"


class Restaurant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    address = models.TextField()
    slug = models.CharField(max_length=120, unique=True)

    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    postal_code = models.CharField(max_length=7)
    phone = models.CharField(max_length=20, blank=True)
    timezone = models.CharField(max_length=64, validators=[validate_timezone])
    # no booking in 5 minutes
    min_advance_minutes = models.PositiveSmallIntegerField(default=60)
    # cannot book a year ahead
    max_advance_days = models.PositiveSmallIntegerField(default=60)
    # when booking starts every 30 minutes
    slot_interval_minutes = models.PositiveSmallIntegerField(default=30)
    # how long you can hold a table
    default_dining_minutes = models.PositiveSmallIntegerField(default=90)
    # largest group Restaurant accepts online
    max_party_size = models.PositiveSmallIntegerField(default=15)
    # if customer don't confirm in 15 minutes that table is released
    hold_minutes = models.PositiveSmallIntegerField(default=15)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(slot_interval_minutes__gt=0),
                name="restaurant_slot_interval_positive_check"
            ),

            models.CheckConstraint(
                condition=models.Q(default_dining_minutes__gt=0),
                name="restaurant_dining_minutes_positive_check"
            )
        ]
        # create combine index on city, is_active for faster search
        indexes = [models.Index(fields=["city", "is_active"])]

    def save(self, *args, **kwargs):
        # create slug from name
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name}"
