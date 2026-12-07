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

    def test_bus_type_filter(self):
        route = Route.objects.first()
        ac_bus = Bus.objects.create(name='AC Bus', plate_number='X-2', total_seats=40, bus_type='ac')
        Schedule.objects.create(
            route=route, bus=ac_bus, departure_time=timezone.now() + timedelta(days=1), fare=200
        )
        url = '/api/transport/schedules/'
        self.assertEqual(len(self.client.get(url).data), 2)
        res = self.client.get(url, {'bus_type': 'ac'})
        self.assertEqual(len(res.data), 1)
        self.assertEqual(res.data[0]['bus_type'], 'ac')
        self.assertEqual(len(self.client.get(url, {'bus_type': 'non_ac'}).data), 1)

    def test_bus_name_filter_shows_all_schedules_of_that_bus(self):
        route = Route.objects.first()
        sr = Bus.objects.create(name='SR Travels', plate_number='X-3', total_seats=40, bus_type='ac')
        for days in (1, 2):
            Schedule.objects.create(
                route=route, bus=sr, departure_time=timezone.now() + timedelta(days=days), fare=300
            )
        res = self.client.get('/api/transport/schedules/', {'bus': 'SR Travels'})
        self.assertEqual(len(res.data), 2)
        self.assertEqual(res.data[0]['bus'], 'SR Travels')

    def test_bus_list(self):
        Bus.objects.create(name='SR Travels', plate_number='X-3', total_seats=40, bus_type='ac')
        res = self.client.get('/api/transport/buses/')
        self.assertEqual(len(res.data), 2)
        self.assertIn('bus_type', res.data[0])