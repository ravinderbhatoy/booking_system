from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from .models import Reservation
from .serializers import ReservationSerializer, ReservationCreateSerializer
from .services import book_reservation

# Create your views here.


class ReservationViewSet(viewsets.GenericViewSet):
    permission_classes = [IsAuthenticated]

    # this will render html form for creating reservation
    # similar to how .ModelView does by default
    def get_serializer_class(self):
        if self.action == 'create':
            return ReservationCreateSerializer
        return ReservationSerializer

    @action(detail=True, methods=['PATCH'], url_path='cancel')
    def cancel(self, request, pk=None):
        reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
        try:
            reservation.cancel()
        except ValidationError as exc:
            return Response(
                {"detail": exc.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(self.get_serializer(reservation).data,
                        status=status.HTTP_200_OK)

    def create(self, request):
        serializer = ReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            reservation = book_reservation(
                user=request.user,
                restaurant=data["restaurant"],
                party_size=data["party_size"],
                booking_date=data["date"],
                booking_time=data["time"],
                idempotency_key=data["idempotency_key"],
            )

        except ValidationError as exc:
            return Response(
                exc.message_dict,
                status=status.HTTP_400_BAD_REQUEST
            )

        if reservation is None:
            return Response(
                {"detail": "No suitable table is available for that time."},
                status=status.HTTP_409_CONFLICT,
            )

        return Response(
            self.get_serializer(reservation).data,
            status=status.HTTP_201_CREATED,
        )

    def list(self, request):
        user = request.user
        reservations = (
            Reservation.objects
            .filter(user=user)
            .select_related("table", "table__restaurant")
            .order_by("-starts_at")
        )
        serializer = ReservationSerializer(reservations, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
