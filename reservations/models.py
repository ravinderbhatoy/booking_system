import uuid

from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import (
    DateTimeRangeField,
    RangeBoundary,
    RangeOperators,
)
from django.db import models
from django.core.exceptions import ValidationError

# Func allows calling database functions from ORM
from django.db.models import Func, Q


class TsTzRange(Func):
    """
    This is a custom Django database function.
    PostgreSQL has a function called TSTZRANGE.
    It creates a range between two timestamps with time zone information.
    e.g
    TSTZRANGE(
        '2026-12-23 19:00:00+05:30',
        '2026-12-23 20:00:00+05:30'
    )
    """
    function = "TSTZRANGE"
    output_field = DateTimeRangeField()


class Reservation(models.Model):
    class Status(models.TextChoices):
        HELD = "held", "Held"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"
        NO_SHOW = "no_show", "No show"

    # statuses that occupy a table
    ACTIVE_STATUSES = [Status.HELD, Status.CONFIRMED]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    table = models.ForeignKey(
        "restaurants.DiningTable", on_delete=models.PROTECT, related_name="reservations"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reservations"
    )
    party_size = models.PositiveSmallIntegerField()
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.HELD
    )
    hold_expires_at = models.DateTimeField(null=True, blank=True)
    # This helps prevent duplicate reservations when a client sends the same booking request multiple times.
    idempotency_key = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(ends_at__gt=models.F("starts_at")),
                name="reservation_ends_after_start",
            ),
            models.CheckConstraint(
                condition=Q(party_size__gt=0),
                name="reservation_party_size_positive",
            ),
            # A particular user cannot have two reservations with the same idempotency key.
            # avoid double clicks registers bcz of slow response
            models.UniqueConstraint(
                fields=["user", "idempotency_key"],
                name="unique_idempotency_key_per_user",
            ),
            # ---- ExclusionConstraint allows to define conditions that must not be simultaneously true for two rows.
            # if a table get's booked at the same time slot
            # it will be rejected by the database
            ExclusionConstraint(
                expressions=[
                    # Whether 2 reservations belong to the same table
                    ("table", RangeOperators.EQUAL),  # -- Btree_Gist is needed here
                    (TsTzRange("starts_at", "ends_at", RangeBoundary()),  # -- GiST can handle range searches
                     RangeOperators.OVERLAPS),
                ],
                # apply the exclusion constraint only to rows whose status is held or confirmed.
                condition=Q(status__in=["held", "confirmed"]),
                name="no_overlapping_active_reservations",
            ),
        ]

    def cancel(self):
        if self.status not in self.ACTIVE_STATUSES:
            raise ValidationError("This reservation cannot be cancelled")

        self.status = self.Status.CANCELLED
        self.save(update_fields=['updated_at', 'status'])

    def __str__(self):
        return f"{self.pk} ({self.status})"
