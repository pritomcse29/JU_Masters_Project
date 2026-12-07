from django.db import models

from bookings.models import Booking
from encryption.ciphers import decrypt, encrypt


class Payment(models.Model):
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    booking = models.ForeignKey(Booking, related_name='payments', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    reference_enc = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def set_reference(self, value):
        self.reference_enc = encrypt(value, 'aes-gcm')

    def get_reference(self):
        return decrypt(self.reference_enc) if self.reference_enc else ''