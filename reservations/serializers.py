from .models import Reservation
from restaurants.models import Restaurant, DiningTable
from rest_framework import serializers


class ReservationRestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = [
            'id', 'name'
        ]


class ReservationTableSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiningTable
        fields = [
            'id', 'zone', 'capacity',
        ]


class ReservationSerializer(serializers.ModelSerializer):
    # because table is linked to the Restaurant
    # we are fetching (source) from table
    restaurant = ReservationRestaurantSerializer(
        source='table.restaurant',
        read_only=True
    )

    table = ReservationTableSerializer(
        read_only=True
    )

    class Meta:
        model = Reservation
        fields = [
            "id",
            "restaurant",
            "table",
            "party_size",
            "starts_at",
            "ends_at",
            "status",
        ]


class ReservationCreateSerializer(serializers.ModelSerializer):
    restaurant = serializers.PrimaryKeyRelatedField(
        queryset=Restaurant.objects.all()
    )
    party_size = serializers.IntegerField(min_value=1)

    class Meta:
        model = Reservation
        fields = [
            'restaurant',
            'starts_at',
            'ends_at',
            'party_size',
            'idempotency_key'
        ]

    def validate(self, attrs):
        if attrs['ends_at'] <= attrs['starts_at']:
            raise serializers.ValidationError(
                {'ends_at': "End time must be after start time"}
            )
        return attrs
