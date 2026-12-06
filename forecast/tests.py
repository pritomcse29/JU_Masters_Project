from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from accounts.models import User
from .ml import predict, train
from datetime import timedelta

from django.utils import timezone

from bookings.models import Booking
from transport.models import Stop, Route, Bus, Schedule

class ForecastTest(SimpleTestCase):
    def test_model_beats_baseline(self):
        result = train()
        self.assertLess(result['model_rmse'], result['baseline_rmse'])

    def test_prediction_in_valid_range(self):
        train()
        for hour in (6, 8, 13, 20):
            value = predict(0, hour, 0)
            self.assertTrue(0 <= value <= 40)

    def test_rush_hour_higher_than_midday(self):
        train()
        self.assertGreater(predict(1, 8, 0), predict(1, 13, 0))


class ForecastPermissionTest(APITestCase):
    def test_passenger_cannot_use_forecast(self):
        user = User.objects.create_user(username='p', email='p@t.com', password='Test@12345')
        self.client.force_authenticate(user=user)
        res = self.client.get('/api/forecast/predict/?schedule=1')
        self.assertEqual(res.status_code, 403)


class DashboardTest(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='ad', email='ad@t.com', password='Test@12345', role='admin'
        )
        self.passenger = User.objects.create_user(
            username='pa', email='pa@t.com', password='Test@12345'
        )
        a = Stop.objects.create(name='A')
        b = Stop.objects.create(name='B')
        route = Route.objects.create(name='A to B')
        bus = Bus.objects.create(name='Bus', plate_number='X-1', total_seats=40)
        schedule = Schedule.objects.create(
            route=route, bus=bus, departure_time=timezone.now() + timedelta(days=1), fare=100
        )
        Booking.objects.create(
            user=self.passenger, schedule=schedule, seat_number=1,
            boarding_stop=a, dropping_stop=b, status='confirmed',
        )

    def test_admin_sees_counts_and_revenue(self):
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/forecast/dashboard/')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['bookings']['confirmed'], 1)
        self.assertEqual(res.data['revenue'], '100.00')
        self.assertEqual(res.data['upcoming'][0]['booked'], 1)

    def test_passenger_blocked(self):
        self.client.force_authenticate(user=self.passenger)
        self.assertEqual(self.client.get('/api/forecast/dashboard/').status_code, 403)