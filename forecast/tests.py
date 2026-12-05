from django.test import SimpleTestCase
from rest_framework.test import APITestCase

from accounts.models import User
from .ml import predict, train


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