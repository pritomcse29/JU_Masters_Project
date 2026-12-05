from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from encryption.ciphers import encrypt, decrypt

class User(AbstractUser):
    ROLE_CHOICES =[
        ('passenger','Passenger'),
        ('admin','Admin'),
        ('operator','Operator'),
    ]
    email= models.EmailField(unique=True)
    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default='passenger')


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name='profile', on_delete=models.CASCADE)
    phone_enc = models.JSONField(null=True, blank=True)
    nid_enc = models.JSONField(null=True, blank=True)
    emergency_enc = models.JSONField(null=True, blank=True)

    def set_field(self, name, value, algorithm='aes-gcm'):
        setattr(self, name + '_enc', encrypt(value, algorithm) if value else None)

    def get_field(self, name):
        record = getattr(self, name + '_enc')
        return decrypt(record) if record else ''