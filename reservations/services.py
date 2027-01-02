from restaurants.models import Restaurant, DiningTable
from reservations.models import Reservation
from accounts.models import User
from datetime import date, time, datetime, timedelta, timezone as dt_timezone
from django.db import IntegrityError, transaction
from django.core.exceptions import ValidationError
from zoneinfo import ZoneInfo

"""
This is an improved version given by codex
Problem it solves: There’s one subtle issue in the exclude(). Because reservations is a reverse relationship, Django doesn’t guarantee that all three conditions in that single exclude() match the same reservation. A table with several reservations could be skipped incorrectly. """
# overlapping_reservations = Reservation.objects.filter(
#     table_id=OuterRef("pk"),
#     status__in=Reservation.ACTIVE_STATUSES,
#     starts_at__lt=ends_at,
#     ends_at__gt=starts_at,
# )
#
# available_tables = (
#     DiningTable.objects.filter(
#         restaurant=restaurant,
#         is_active=True,
#         capacity__gte=party_size,
#     )
#     .annotate(has_overlap=Exists(overlapping_reservations))
#     .filter(has_overlap=False)
#     .order_by("capacity", "pk")
# )
#
# return available_tables.first()


def find_table(restaurant: Restaurant, party_size: int, starts_at: datetime,
               ends_at: datetime) -> DiningTable | None:
    available_tables = (
        DiningTable.objects.filter(
            restaurant=restaurant,
            is_active=True,
            capacity__gte=party_size
        ).exclude(
            # exclude those tables already held and overlaps with new
            # reservation
            reservations__status__in=Reservation.ACTIVE_STATUSES,
            reservations__starts_at__lt=ends_at,
            reservations__ends_at__gt=starts_at
        ).order_by("capacity")
    )
    return available_tables.first()


def book_reservation(
        user: User,
        restaurant: Restaurant,
        party_size: int,
        booking_date: date,
        booking_time: time,
        idempotency_key: str
) -> Reservation | None:

    if party_size > restaurant.max_party_size:
        raise ValidationError({
            "party_size": f"Maximum party size is {restaurant.max_party_size}."
        })

    try:
        """
        (A)CID
        transaction.atomic() ensures either all changes get commited
        or none will take effect incase any exception occur
        """
        with transaction.atomic():

            local_start = datetime.combine(
                booking_date,
                booking_time,
                tzinfo=ZoneInfo("Asia/Kolkata")
            )

            local_end = local_start + timedelta(
                minutes=restaurant.default_dining_minutes
            )

            shift = (
                restaurant.opening_hours.filter(
                    weekday=booking_date.weekday()
                ).first()
            )

            if shift is None:
                raise ValidationError({
                    "time": "The restaurant is closed that day"
                })

            if (local_start.time() < shift.opens_at
                    or local_end.date() != booking_date
                    or local_end.time() > shift.closes_at):
                raise ValidationError({
                    "time": "The reservation must fit within the restaurant's opening hours."
                })

            starts_at = local_start.astimezone(dt_timezone.utc)
            ends_at = starts_at + timedelta(
                minutes=restaurant.default_dining_minutes
            )

            # match with restaurant timing

            # check for duplicate reservation
            existing = Reservation.objects.filter(
                user=user,
                idempotency_key=idempotency_key).first()

            if existing:
                return existing

            # no table for reservation
            dining_table = find_table(restaurant, party_size, starts_at, ends_at)
            if dining_table is None:
                return None

            return Reservation.objects.create(
                user=user,
                table=dining_table,
                party_size=party_size,
                starts_at=starts_at,
                ends_at=ends_at,
                status=Reservation.Status.CONFIRMED,
                idempotency_key=idempotency_key
            )
    except IntegrityError:
        # a concurrent request may have save this idempotency_key
        existing = Reservation.objects.filter(
            user=user,
            idempotency_key=idempotency_key
        ).first()

        if existing:
            return existing

        return None
