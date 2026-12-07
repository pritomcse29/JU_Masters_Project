from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from transport.models import Stop, Route, RouteStop, Bus, Schedule
from .models import Booking


class BookingApiTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='b1', email='b1@t.com', password='Test@12345')
        self.client.force_authenticate(user=self.user)
        self.a = Stop.objects.create(name='A')
        self.b = Stop.objects.create(name='B')
        route = Route.objects.create(name='A to B')
        RouteStop.objects.create(route=route, stop=self.a, order=1, offset_minutes=0)
        RouteStop.objects.create(route=route, stop=self.b, order=2, offset_minutes=30)
        bus = Bus.objects.create(name='Bus', plate_number='X-1', total_seats=40)
        self.schedule = Schedule.objects.create(
            route=route, bus=bus, departure_time=timezone.now() + timedelta(days=1), fare=100
        )

    def book(self, seat):
        return self.client.post('/api/bookings/', {
            'schedule': self.schedule.id, 'seat_number': seat,
            'boarding_stop': self.a.id, 'dropping_stop': self.b.id,
        })

    def test_booking_and_my_list_have_names(self):
        res = self.book(3)
        self.assertEqual(res.status_code, 201)
        res = self.client.get('/api/bookings/my/')
        self.assertEqual(res.data[0]['route'], 'A to B')
        self.assertEqual(res.data[0]['boarding_name'], 'A')

    def test_same_seat_twice_rejected(self):
        self.book(3)
        self.assertEqual(self.book(3).status_code, 400)

    def test_wrong_stop_order_rejected(self):
        res = self.client.post('/api/bookings/', {
            'schedule': self.schedule.id, 'seat_number': 4,
            'boarding_stop': self.b.id, 'dropping_stop': self.a.id,
        })
        self.assertEqual(res.status_code, 400)

    def test_cannot_cancel_other_users_booking(self):
        self.book(5)
        booking_id = self.client.get('/api/bookings/my/').data[0]['id']
        other = User.objects.create_user(username='b2', email='b2@t.com', password='Test@12345')
        self.client.force_authenticate(user=other)
        res = self.client.post(f'/api/bookings/{booking_id}/cancel/')
        self.assertEqual(res.status_code, 404)

    def test_new_booking_has_expiry(self):
        res = self.book(5)
        self.assertIsNotNone(res.data['expires_at'])

    def test_expired_booking_frees_seat(self):
        self.book(3)
        Booking.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        res = self.client.get(f'/api/bookings/seats/{self.schedule.id}/')
        self.assertFalse(res.data[2]['booked'])
        self.assertEqual(Booking.objects.get().status, 'expired')
        other = User.objects.create_user(username='b3', email='b3@t.com', password='Test@12345')
        self.client.force_authenticate(user=other)
        self.assertEqual(self.book(3).status_code, 201)

    def test_expired_booking_cannot_be_paid(self):
        self.book(4)
        booking = Booking.objects.get()
        Booking.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        res = self.client.post('/api/payments/pay/', {'booking': booking.id, 'outcome': 'success'})
        self.assertEqual(res.status_code, 400)
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'expired')

    def test_pickup_note_saved_and_returned(self):
        res = self.client.post('/api/bookings/', {
            'schedule': self.schedule.id, 'seat_number': 8,
            'boarding_stop': self.a.id, 'dropping_stop': self.b.id,
            'pickup_note': '  In front of   FutureOn Academy ',
        })
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data['pickup_note'], 'In front of FutureOn Academy')
        mine = self.client.get('/api/bookings/my/')
        self.assertEqual(mine.data[0]['pickup_note'], 'In front of FutureOn Academy')

    def test_too_long_pickup_note_rejected(self):
        res = self.client.post('/api/bookings/', {
            'schedule': self.schedule.id, 'seat_number': 9,
            'boarding_stop': self.a.id, 'dropping_stop': self.b.id,
            'pickup_note': 'x' * 200,
        })
        self.assertEqual(res.status_code, 400)