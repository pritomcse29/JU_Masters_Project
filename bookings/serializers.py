from rest_framework import serializers

from .models import Booking, release_expired_bookings


class BookingSerializer(serializers.ModelSerializer):
    route = serializers.CharField(source='schedule.route.name', read_only=True)
    departure_time = serializers.DateTimeField(source='schedule.departure_time', read_only=True)
    fare = serializers.DecimalField(source='schedule.fare', max_digits=8, decimal_places=2, read_only=True)
    boarding_name = serializers.CharField(source='boarding_stop.name', read_only=True)
    dropping_name = serializers.CharField(source='dropping_stop.name', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'schedule', 'seat_number', 'boarding_stop', 'dropping_stop', 'pickup_note',
            'status', 'created_at', 'expires_at',
            'route', 'departure_time', 'fare', 'boarding_name', 'dropping_name',
        ]
        read_only_fields = ['id', 'status', 'created_at', 'expires_at']

    def validate_pickup_note(self, value):
        return ' '.join(value.split())

    def validate(self, data):
        release_expired_bookings()
        schedule = data['schedule']
        seat = data['seat_number']

        if seat < 1 or seat > schedule.bus.total_seats:
            raise serializers.ValidationError('Invalid seat number')

        orders = {rs.stop_id: rs.order for rs in schedule.route.route_stops.all()}
        b = orders.get(data['boarding_stop'].id)
        d = orders.get(data['dropping_stop'].id)
        if b is None or d is None:
            raise serializers.ValidationError('Stop is not on this route')
        if b >= d:
            raise serializers.ValidationError('Boarding must be before dropping')

        taken = Booking.objects.filter(schedule=schedule, seat_number=seat).exclude(
            status__in=['cancelled', 'expired']
        )
        if taken.exists():
            raise serializers.ValidationError('Seat already booked')
        return data