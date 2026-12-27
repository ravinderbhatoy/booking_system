from restaurants.models import Restaurant, DiningTable
from reservations.models import Reservation
from datetime import datetime

"""
This is an improved version given by codex
Problem it solves: There’s one subtle issue in the exclude(). Because reservations is a reverse relationship, Django doesn’t guarantee that all three conditions in that single exclude() match the same reservation. A table with several reservations could be skipped incorrectly.
"""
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
