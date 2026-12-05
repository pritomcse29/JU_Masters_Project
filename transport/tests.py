from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Stop, Route, RouteStop, Bus, Schedule


class SearchTest(APITestCase):
    def setUp(self):
        route = Route.objects.create(name='A to C')
        for i, name in enumerate(['A', 'JU Dairy Gate', 'C']):
            RouteStop.objects.create(
                route=route, stop=Stop.objects.create(name=name), order=i + 1, offset_minutes=i * 20
            )
        bus = Bus.objects.create(name='Bus', plate_number='X-1', total_seats=40)
        Schedule.objects.create(
            route=route, bus=bus, departure_time=timezone.now() + timedelta(days=1), fare=100
        )

    def test_from_to_in_order_found(self):
        res = self.client.get('/api/transport/schedules/', {'from': 'A', 'to': 'JU'})
        self.assertEqual(len(res.data), 1)

    def test_wrong_direction_not_found(self):
        res = self.client.get('/api/transport/schedules/', {'from': 'C', 'to': 'A'})
        self.assertEqual(len(res.data), 0)

    def test_middle_stop_boarding(self):
        res = self.client.get('/api/transport/schedules/', {'from': 'JU', 'to': 'C'})
        self.assertEqual(len(res.data), 1)
        
    def test_schedule_detail_has_stop_ids(self):
        sid = Schedule.objects.first().id
        res = self.client.get(f'/api/transport/schedules/{sid}/')
        self.assertEqual(res.status_code, 200)
        self.assertIn('id', res.data['stops'][0])