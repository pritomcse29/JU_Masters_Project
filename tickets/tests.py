import base64
from datetime import timedelta

from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from bookings.models import Booking
from transport.models import Stop, Route, RouteStop, Bus, Schedule
from .models import Ticket
from .signing import b64d, b64e

KEY = base64.urlsafe_b64encode(b'h' * 32).decode()


@override_settings(HMAC_KEY=KEY)
class TicketTest(APITestCase):
    def setUp(self):
        self.passenger = User.objects.create_user(username='p', email='p@t.com', password='Test@12345')
        self.operator = User.objects.create_user(
            username='o', email='o@t.com', password='Test@12345', role='operator'
        )
        a = Stop.objects.create(name='A')
        b = Stop.objects.create(name='B')
        route = Route.objects.create(name='A to B')
        RouteStop.objects.create(route=route, stop=a, order=1, offset_minutes=0)
        RouteStop.objects.create(route=route, stop=b, order=2, offset_minutes=30)
        bus = Bus.objects.create(name='Bus', plate_number='X-1', total_seats=40)
        self.schedule = Schedule.objects.create(
            route=route, bus=bus,
            departure_time=timezone.now() + timedelta(days=1), fare=100,
        )
        self.booking = Booking.objects.create(
            user=self.passenger, schedule=self.schedule, seat_number=1,
            boarding_stop=a, dropping_stop=b, status='confirmed',
        )

    def issue(self):
        self.client.force_authenticate(user=self.passenger)
        return self.client.post('/api/tickets/issue/', {'booking': self.booking.id}).data['token']

    def verify(self, token):
        self.client.force_authenticate(user=self.operator)
        return self.client.post('/api/tickets/verify/', {'token': token})

    def test_valid_ticket(self):
        res = self.verify(self.issue())
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['seat'], 1)

    def test_replay_rejected(self):
        token = self.issue()
        self.verify(token)
        res = self.verify(token)
        self.assertEqual(res.status_code, 409)

    def test_tampered_payload_rejected(self):
        body, sig = self.issue().split('.')
        text = b64d(body).decode().replace('"seat":1', '"seat":9')
        fake = b64e(text.encode()) + '.' + sig
        self.assertEqual(self.verify(fake).status_code, 400)

    def test_garbage_token_rejected(self):
        self.assertEqual(self.verify('abc').status_code, 400)

    def test_expired_ticket_rejected(self):
        token = self.issue()
        Ticket.objects.update(expires_at=timezone.now() - timedelta(hours=1))
        # token carries its own expiry, so build a fresh one from the changed ticket
        token = self.issue()
        self.assertEqual(self.verify(token).status_code, 400)

    def test_unconfirmed_booking_cannot_get_ticket(self):
        self.booking.status = 'pending'
        self.booking.save()
        self.client.force_authenticate(user=self.passenger)
        res = self.client.post('/api/tickets/issue/', {'booking': self.booking.id})
        self.assertEqual(res.status_code, 400)

    def test_cancelled_booking_ticket_rejected(self):
        token = self.issue()
        self.booking.status = 'cancelled'
        self.booking.save()
        self.assertEqual(self.verify(token).status_code, 400)

    def test_passenger_cannot_verify(self):
        token = self.issue()
        res = self.client.post('/api/tickets/verify/', {'token': token})
        self.assertEqual(res.status_code, 403)
    
    def test_qr_image_returned(self):
        self.client.force_authenticate(user=self.passenger)
        res = self.client.post('/api/tickets/issue/', {'booking': self.booking.id})
        self.assertTrue(res.data['qr'].startswith('data:image/png;base64,'))