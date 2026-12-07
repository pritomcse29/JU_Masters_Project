from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole, IsOperatorRole
from bookings.models import Booking, release_expired_bookings
from transport.models import Schedule
from .ml import predict


class PredictView(APIView):
    permission_classes = [IsOperatorRole | IsAdminRole]

    def get(self, request):
        schedule = get_object_or_404(Schedule, pk=request.query_params.get('schedule'))
        when = timezone.localtime(schedule.departure_time)
        try:
            seats = predict(when.weekday(), when.hour, 0)
        except FileNotFoundError:
            raise ValidationError('Model not trained yet')
        return Response({
            'schedule': schedule.id,
            'predicted_seats': seats,
            'total_seats': schedule.bus.total_seats,
        })


class DashboardView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        release_expired_bookings()
        real = Booking.objects.filter(schedule__is_synthetic=False)

        counts = {'pending': 0, 'confirmed': 0, 'cancelled': 0, 'expired': 0}
        for row in real.values('status').annotate(n=Count('id')):
            counts[row['status']] = row['n']

        total = real.filter(status='confirmed').aggregate(t=Sum('schedule__fare'))['t']

        schedules = (
            Schedule.objects.select_related('route', 'bus')
            .filter(is_synthetic=False, departure_time__gte=timezone.now())
            .order_by('departure_time')[:10]
        )
        upcoming = []
        for s in schedules:
            when = timezone.localtime(s.departure_time)
            try:
                predicted = predict(when.weekday(), when.hour, 0)
            except FileNotFoundError:
                predicted = None
            booked = Booking.objects.filter(schedule=s).exclude(
                status__in=['cancelled', 'expired']
            ).count()
            upcoming.append({
                'id': s.id,
                'route': s.route.name,
                'departure_time': s.departure_time,
                'total_seats': s.bus.total_seats,
                'booked': booked,
                'predicted': predicted,
            })

        return Response({
            'bookings': counts,
            'revenue': f'{(total or 0):.2f}',
            'upcoming': upcoming,
        })