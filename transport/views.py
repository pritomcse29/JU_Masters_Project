from rest_framework import generics
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny

from .models import Bus, Stop, Schedule
from .serializers import BusSerializer, StopSerializer, ScheduleSerializer


class StopListView(generics.ListAPIView):
    queryset = Stop.objects.all()
    serializer_class = StopSerializer
    permission_classes = [AllowAny]
    filter_backends = [SearchFilter]
    search_fields = ['name']


class BusListView(generics.ListAPIView):
    queryset = Bus.objects.all().order_by('name')
    serializer_class = BusSerializer
    permission_classes = [AllowAny]


class ScheduleListView(generics.ListAPIView):
    serializer_class = ScheduleSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Schedule.objects.select_related('route', 'bus').filter(
            is_synthetic=False
        ).order_by('departure_time')
        params = self.request.query_params
        date = params.get('date')
        stop = params.get('stop')
        from_name = params.get('from')
        to_name = params.get('to')
        bus_type = params.get('bus_type')
        bus_name = params.get('bus')

        if bus_type in ('ac', 'non_ac'):
            qs = qs.filter(bus__bus_type=bus_type)
        if bus_name:
            qs = qs.filter(bus__name__iexact=bus_name)
        if date:
            qs = qs.filter(departure_time__date=date)
        if stop:
            qs = qs.filter(route__route_stops__stop__name__icontains=stop).distinct()

        if from_name and to_name:
            keep = []
            for s in qs:
                items = [(rs.stop.name.lower(), rs.order) for rs in s.route.route_stops.select_related('stop')]
                f = [o for n, o in items if from_name.lower() in n]
                t = [o for n, o in items if to_name.lower() in n]
                if f and t and min(f) < max(t):
                    keep.append(s.id)
            qs = qs.filter(id__in=keep)
        return qs


class ScheduleDetailView(generics.RetrieveAPIView):
    queryset = Schedule.objects.select_related('route', 'bus')
    serializer_class = ScheduleSerializer
    permission_classes = [AllowAny]