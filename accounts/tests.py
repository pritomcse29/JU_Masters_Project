import base64

from django.test import override_settings
from rest_framework.test import APITestCase

from .models import User, Profile

KEY = base64.urlsafe_b64encode(b'a' * 32).decode()
DATA = {'phone': '01711111111', 'nid': '1234567890', 'emergency': '01822222222'}


@override_settings(ENC_KEYS={'v1': KEY}, ENC_CURRENT_KEY_VERSION='v1')
class ProfileTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='p1', email='p1@test.com', password='Test@12345'
        )
        self.client.force_authenticate(user=self.user)

    def test_save_and_read(self):
        res = self.client.put('/api/auth/profile/', DATA, format='json')
        self.assertEqual(res.status_code, 200)
        res = self.client.get('/api/auth/profile/')
        self.assertEqual(res.data['phone'], DATA['phone'])
        self.assertEqual(res.data['nid'], DATA['nid'])

    def test_database_has_no_plaintext(self):
        self.client.put('/api/auth/profile/', DATA, format='json')
        profile = Profile.objects.get(user=self.user)
        stored = str(profile.phone_enc) + str(profile.nid_enc) + str(profile.emergency_enc)
        for value in DATA.values():
            self.assertNotIn(value, stored)

    def test_invalid_phone_rejected(self):
        res = self.client.put('/api/auth/profile/', {'phone': '123'}, format='json')
        self.assertEqual(res.status_code, 400)

    def test_login_required(self):
        self.client.force_authenticate(user=None)
        res = self.client.get('/api/auth/profile/')
        self.assertEqual(res.status_code, 401)

    def test_user_sees_only_own_data(self):
        self.client.put('/api/auth/profile/', DATA, format='json')
        other = User.objects.create_user(
            username='p2', email='p2@test.com', password='Test@12345'
        )
        self.client.force_authenticate(user=other)
        res = self.client.get('/api/auth/profile/')
        self.assertEqual(res.data['phone'], '')
        
class RegisterTest(APITestCase):
    URL = '/api/auth/register/'

    def post(self, **extra):
        data = {'username': 'n1', 'email': 'n1@t.com', 'password': 'Test@12345'}
        data.update(extra)
        return self.client.post(self.URL, data, format='json')

    def test_register_creates_passenger(self):
        res = self.post()
        self.assertEqual(res.status_code, 201)
        self.assertEqual(User.objects.get(username='n1').role, 'passenger')
        self.assertNotIn('password', res.data)

    def test_cannot_register_as_admin(self):
        self.post(role='admin')
        self.assertEqual(User.objects.get(username='n1').role, 'passenger')

    def test_short_password_rejected(self):
        self.assertEqual(self.post(password='123').status_code, 400)

    def test_duplicate_email_rejected(self):
        self.post()
        self.assertEqual(self.post(username='n2').status_code, 400)