import uuid

from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsPassengerRole
from audit.utils import log
from bookings.models import Booking, release_expired_bookings
from .models import Payment


class DemoPayView(APIView):
    permission_classes = [IsPassengerRole]

    def post(self, request):
        release_expired_bookings()
        booking = get_object_or_404(
            Booking, pk=request.data.get('booking'), user=request.user
        )
        outcome = request.data.get('outcome')

        if outcome not in ('success', 'failed', 'cancelled'):
            raise ValidationError('outcome must be success, failed or cancelled')
        if booking.status == 'expired':
            raise ValidationError('Booking expired. Please book again.')
        if booking.status != 'pending':
            raise ValidationError('Booking is not pending')

        reference = uuid.uuid4().hex
        payment = Payment(booking=booking, amount=booking.schedule.fare, status=outcome)
        payment.set_reference(reference)
        payment.save()

        if outcome == 'success':
            booking.status = 'confirmed'
            booking.save()
        elif outcome == 'cancelled':
            booking.status = 'cancelled'
            booking.save()

        log('payment_' + outcome, request=request, detail=f'booking {booking.id}')

        return Response({
            'payment_status': payment.status,
            'booking_status': booking.status,
            'reference': reference,
        })