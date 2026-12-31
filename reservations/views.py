from django.shortcuts import render
from django.core.exceptions import ValidationError
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Reservation
from accounts.models import User
from .serializers import ReservationSerializer, ReservationCreateSerializer
from .services import book_reservation

# Create your views here.


class ReservationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    # this will render html form for creating reservation
    # similar to how .ModelView does by default
    def get_serializer(self, *args, **kwargs):
        serializer_class = (
            ReservationCreateSerializer
            if self.action == 'create'
            else ReservationSerializer
        )
        return serializer_class(*args, **kwargs)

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

        response_serializer = ReservationSerializer(reservation)
        return Response(
            response_serializer.data,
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
