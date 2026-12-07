from django.core.management.base import BaseCommand, CommandError

from forecast.seed import seed_synthetic_history


class Command(BaseCommand):
    help = 'Create SYNTHETIC (fake) booking history for the demo'

    def add_arguments(self, parser):
        parser.add_argument('--days', type=int, default=180)

    def handle(self, *args, **options):
        try:
            schedules, bookings = seed_synthetic_history(days=options['days'])
        except ValueError as error:
            raise CommandError(str(error))
        self.stdout.write('NOTE: this data is synthetic (fake)')
        self.stdout.write(f'Created {schedules} past schedules and {bookings} bookings')