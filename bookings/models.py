from datetime import timedelta

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from transport.models import Schedule, Stop


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='bookings', on_delete=models.CASCADE)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    seat_number = models.PositiveIntegerField()
    boarding_stop = models.ForeignKey(Stop, related_name='+', on_delete=models.PROTECT)
    dropping_stop = models.ForeignKey(Stop, related_name='+', on_delete=models.PROTECT)
    pickup_note = models.CharField(max_length=120, blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['schedule', 'seat_number'],
                condition=~Q(status__in=['cancelled', 'expired']),
                name='unique_active_seat',
            )
        ]

    def save(self, *args, **kwargs):
        if self.pk is None and self.status == 'pending' and self.expires_at is None:
            minutes = getattr(settings, 'SEAT_LOCK_MINUTES', 10)
            self.expires_at = timezone.now() + timedelta(minutes=minutes)
        super().save(*args, **kwargs)


def release_expired_bookings():
    return Booking.objects.filter(
        status='pending', expires_at__lt=timezone.now()
    ).update(status='expired')