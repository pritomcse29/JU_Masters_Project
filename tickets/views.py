import uuid
from datetime import timedelta

import segno
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole, IsOperatorRole, IsPassengerRole
from audit.utils import log
from bookings.models import Booking
from .models import Ticket
from .signing import sign, verify


class IssueTicketView(APIView):
    permission_classes = [IsPassengerRole]

    def post(self, request):
        booking = get_object_or_404(Booking, pk=request.data.get('booking'), user=request.user)
        if booking.status != 'confirmed':
            raise ValidationError('Booking is not confirmed')

        ticket, _ = Ticket.objects.get_or_create(
            booking=booking,
            defaults={
                'token_id': uuid.uuid4().hex,
                'expires_at': booking.schedule.departure_time + timedelta(hours=3),
            },
        )
        token = sign({
            'tid': ticket.token_id,
            'bid': booking.id,
            'sid': booking.schedule_id,
            'seat': booking.seat_number,
            'exp': int(ticket.expires_at.timestamp()),
        })
        log('ticket_issued', request=request, detail=f'booking {booking.id}')
        qr = segno.make(token, error='m').png_data_uri(scale=5)
        return Response({'token': token, 'qr': qr})


class VerifyTicketView(APIView):
    permission_classes = [IsOperatorRole | IsAdminRole]

    def reject(self, request, reason):
        log('ticket_rejected', request=request, detail=reason)
        raise ValidationError(reason)

    def post(self, request):
        payload = verify(request.data.get('token', ''))
        if payload is None:
            self.reject(request, 'Invalid ticket')
        if payload['exp'] < timezone.now().timestamp():
            self.reject(request, 'Ticket expired')

        ticket = Ticket.objects.select_related('booking').filter(token_id=payload['tid']).first()
        if ticket is None:
            self.reject(request, 'Invalid ticket')
        if ticket.booking.status != 'confirmed':
            self.reject(request, 'Booking is not valid')

        updated = Ticket.objects.filter(pk=ticket.pk, used_at__isnull=True).update(used_at=timezone.now())
        if updated == 0:
            log('ticket_replay', request=request, detail=f'booking {ticket.booking_id}')
            return Response({'detail': 'Ticket already used'}, status=409)

        log('ticket_verified', request=request, detail=f'booking {ticket.booking_id}')
        return Response({
            'valid': True,
            'seat': payload['seat'],
            'booking': payload['bid'],
            'boarding': ticket.booking.boarding_stop.name,
            'pickup_note': ticket.booking.pickup_note,
             })