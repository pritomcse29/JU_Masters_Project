from django.db import models
from bookings.models import Booking


class Ticket(models.Model):
    booking = models.OneToOneField(Booking, related_name='ticket', on_delete=models.CASCADE)
    token_id = models.CharField(max_length=40, unique=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)