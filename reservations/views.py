from django.shortcuts import render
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

    def create(self, request):
        serializer = ReservationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        reservation = book_reservation(
            user=request.user,
            restaurant=data["restaurant"],
            party_size=data["party_size"],
            starts_at=data["starts_at"],
            ends_at=data["ends_at"],
            idempotency_key=data["idempotency_key"],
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
