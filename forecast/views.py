from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole, IsOperatorRole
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