import random
from datetime import timedelta

from django.db.models import Count
from django.utils import timezone

from accounts.models import User
from bookings.models import Booking
from transport.models import Bus, Route, Schedule

HOURS = [6, 8, 10, 13, 16, 18, 20]


def seed_synthetic_history(days=180, seed=42):
    # SYNTHETIC (fake) booking history, clearly marked with is_synthetic=True
    route = Route.objects.annotate(n=Count('route_stops')).filter(n__gte=2).first()
    bus = Bus.objects.order_by('id').first()
    if route is None or bus is None:
        raise ValueError('Create a route with 2 or more stops and a bus first (use /admin).')

    stops = list(route.route_stops.select_related('stop').order_by('order'))
    first_stop = stops[0].stop
    last_stop = stops[-1].stop
    capacity = min(40, bus.total_seats)

    user, created = User.objects.get_or_create(
        username='synthetic_user', defaults={'email': 'synthetic@example.invalid'}
    )
    if created:
        user.set_unusable_password()
        user.save()

    Schedule.objects.filter(is_synthetic=True).delete()

    rng = random.Random(seed)
    today = timezone.localtime(timezone.now()).replace(minute=0, second=0, microsecond=0)

    schedules = []
    demand = []
    for back in range(days, 0, -1):
        day = today - timedelta(days=back)
        holiday = rng.random() < 0.08
        for hour in HOURS:
            seats = 15
            if hour in (6, 8, 16, 18):
                seats += 15
            if day.weekday() in (4, 5):
                seats -= 6
            if holiday:
                seats -= 8
            seats += rng.randint(-4, 4)
            seats = max(0, min(capacity, seats))
            schedules.append(Schedule(
                route=route, bus=bus, departure_time=day.replace(hour=hour),
                fare=100, is_synthetic=True,
            ))
            demand.append(seats)

    created_schedules = Schedule.objects.bulk_create(schedules)

    bookings = []
    for schedule, seats in zip(created_schedules, demand):
        for seat in range(1, seats + 1):
            bookings.append(Booking(
                user=user, schedule=schedule, seat_number=seat,
                boarding_stop=first_stop, dropping_stop=last_stop, status='confirmed',
            ))
    Booking.objects.bulk_create(bookings, batch_size=2000)
    return len(created_schedules), len(bookings)