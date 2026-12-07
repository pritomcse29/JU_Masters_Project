import tempfile
from datetime import timedelta
from pathlib import Path

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User
from bookings.models import Booking
from transport.models import Stop, Route, RouteStop, Bus, Schedule
from .ml import NotEnoughData, predict, train
from .seed import seed_synthetic_history


def make_route_and_bus():
    a = Stop.objects.create(name='A')
    b = Stop.objects.create(name='B')
    route = Route.objects.create(name='A to B')
    RouteStop.objects.create(route=route, stop=a, order=1, offset_minutes=0)
    RouteStop.objects.create(route=route, stop=b, order=2, offset_minutes=30)
    bus = Bus.objects.create(name='Bus', plate_number='X-1', total_seats=40)
    return a, b, route, bus


class HistoryModelTest(TestCase):
    def setUp(self):
        make_route_and_bus()
        seed_synthetic_history(days=60)
        self.path = Path(tempfile.mkdtemp()) / 'model.joblib'

    def test_model_trained_from_booking_table_beats_baseline(self):
        result = train(path=self.path)
        self.assertGreater(result['rows'], 100)
        self.assertLess(result['model_rmse'], result['baseline_rmse'])

    def test_prediction_in_valid_range(self):
        train(path=self.path)
        for hour in (6, 8, 13, 20):
            value = predict(0, hour, 0, path=self.path)
            self.assertTrue(0 <= value <= 40)

    def test_rush_hour_higher_than_midday(self):
        train(path=self.path)
        self.assertGreater(predict(1, 8, 0, path=self.path), predict(1, 13, 0, path=self.path))

    def test_not_enough_data_is_reported(self):
        Schedule.objects.filter(is_synthetic=True).delete()
        with self.assertRaises(NotEnoughData):
            train(path=self.path)

    def test_seed_is_marked_and_repeatable(self):
        first = Schedule.objects.filter(is_synthetic=True).count()
        self.assertEqual(first, 60 * 7)
        seed_synthetic_history(days=60)
        self.assertEqual(Schedule.objects.filter(is_synthetic=True).count(), first)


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
        a, b, route, bus = make_route_and_bus()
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

    def test_synthetic_history_is_not_counted(self):
        seed_synthetic_history(days=10)
        self.client.force_authenticate(user=self.admin)
        res = self.client.get('/api/forecast/dashboard/')
        self.assertEqual(res.data['bookings']['confirmed'], 1)
        self.assertEqual(res.data['revenue'], '100.00')

    def test_passenger_blocked(self):
        self.client.force_authenticate(user=self.passenger)
        self.assertEqual(self.client.get('/api/forecast/dashboard/').status_code, 403)