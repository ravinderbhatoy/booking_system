from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Reservation
from accounts.models import User
from .serializers import ReservationSerializer

# Create your views here.


class ReservationViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    def list(self, request):
        user = request.user
        reservations = (
            Reservation.objects
            .filter(user=user)
            .select_related("table", "table__restaurant")
            .order_by("-starts_at")
        )
        serializer = ReservationSerializer(reservations, many=True,
                                           context={"request": request})
        return Response(serializer.data, status=status.HTTP_200_OK)
