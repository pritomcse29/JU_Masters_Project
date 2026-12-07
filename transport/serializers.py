from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import Bus, Stop, Schedule


class StopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stop
        fields = ['id', 'name']


class BusSerializer(serializers.ModelSerializer):
    bus_type_label = serializers.CharField(source='get_bus_type_display')

    class Meta:
        model = Bus
        fields = ['id', 'name', 'bus_type', 'bus_type_label']


class ScheduleSerializer(serializers.ModelSerializer):
    route = serializers.CharField(source='route.name')
    bus = serializers.CharField(source='bus.name')
    bus_type = serializers.CharField(source='bus.bus_type')
    bus_type_label = serializers.CharField(source='bus.get_bus_type_display')
    stops = serializers.SerializerMethodField()

    class Meta:
        model = Schedule
        fields = ['id', 'route', 'bus', 'bus_type', 'bus_type_label', 'departure_time', 'fare', 'stops']

    def get_stops(self, obj):
        start = timezone.localtime(obj.departure_time)
        result = []
        for rs in obj.route.route_stops.all():
            t = start + timedelta(minutes=rs.offset_minutes)
            result.append({'id': rs.stop_id, 'stop': rs.stop.name, 'time': t.strftime('%I:%M %p')})
        return result