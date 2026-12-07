import base64
from datetime import timedelta

from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from transport.models import Stop, Route, RouteStop, Bus, Schedule
from .models import AuditLog

KEY = base64.urlsafe_b64encode(b'q' * 32).decode()


@override_settings(ENC_KEYS={'v1': KEY}, ENC_CURRENT_KEY_VERSION='v1')
class AuditTest(APITestCase):
    def setUp(self):
        cache.clear()
        self.a = Stop.objects.create(name='A')
        self.b = Stop.objects.create(name='B')
        route = Route.objects.create(name='A to B')
        RouteStop.objects.create(route=route, stop=self.a, order=1, offset_minutes=0)
        RouteStop.objects.create(route=route, stop=self.b, order=2, offset_minutes=30)
        bus = Bus.objects.create(name='Bus', plate_number='X-1', total_seats=40)
        self.schedule = Schedule.objects.create(
            route=route, bus=bus, departure_time=timezone.now() + timedelta(days=1), fare=100
        )

    def actions(self):
        return list(AuditLog.objects.values_list('action', flat=True))

    def test_register_is_logged(self):
        self.client.post('/api/auth/register/', {
            'username': 'u1', 'email': 'u1@t.com', 'password': 'Test@12345',
        }, format='json')
        self.assertIn('register', self.actions())

    def test_login_success_and_failure_are_logged_without_password(self):
        User.objects.create_user(username='u2', email='u2@t.com', password='Test@12345')
        self.client.post('/api/auth/login/', {'username': 'u2', 'password': 'wrongpass'})
        self.client.post('/api/auth/login/', {'username': 'u2', 'password': 'Test@12345'})
        self.assertIn('login_failed', self.actions())
        self.assertIn('login_success', self.actions())
        for entry in AuditLog.objects.all():
            self.assertNotIn('Test@12345', entry.detail)
            self.assertNotIn('wrongpass', entry.detail)

    def test_booking_payment_and_cancel_are_logged(self):
        user = User.objects.create_user(username='u3', email='u3@t.com', password='Test@12345')
        self.client.force_authenticate(user=user)
        res = self.client.post('/api/bookings/', {
            'schedule': self.schedule.id, 'seat_number': 2,
            'boarding_stop': self.a.id, 'dropping_stop': self.b.id,
        })
        booking_id = res.data['id']
        self.client.post('/api/payments/pay/', {'booking': booking_id, 'outcome': 'success'})
        self.client.post(f'/api/bookings/{booking_id}/cancel/')
        acts = self.actions()
        self.assertIn('booking_created', acts)
        self.assertIn('payment_success', acts)
        self.assertIn('booking_cancelled', acts)

    def test_ticket_replay_and_rejection_are_logged(self):
        passenger = User.objects.create_user(username='u4', email='u4@t.com', password='Test@12345')
        operator = User.objects.create_user(
            username='op', email='op@t.com', password='Test@12345', role='operator'
        )
        self.client.force_authenticate(user=passenger)
        res = self.client.post('/api/bookings/', {
            'schedule': self.schedule.id, 'seat_number': 3,
            'boarding_stop': self.a.id, 'dropping_stop': self.b.id,
        })
        booking_id = res.data['id']
        self.client.post('/api/payments/pay/', {'booking': booking_id, 'outcome': 'success'})
        token = self.client.post('/api/tickets/issue/', {'booking': booking_id}).data['token']

        self.client.force_authenticate(user=operator)
        self.client.post('/api/tickets/verify/', {'token': token})
        self.client.post('/api/tickets/verify/', {'token': token})
        self.client.post('/api/tickets/verify/', {'token': 'fake.token'})
        acts = self.actions()
        self.assertIn('ticket_verified', acts)
        self.assertIn('ticket_replay', acts)
        self.assertIn('ticket_rejected', acts)