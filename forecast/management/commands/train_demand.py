from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from forecast.ml import NotEnoughData, train
from transport.models import Schedule


class Command(BaseCommand):
    help = 'Train the demand model from past bookings in the database'

    def handle(self, *args, **options):
        try:
            result = train()
        except NotEnoughData as error:
            raise CommandError(str(error) + ' Run: python manage.py seed_synthetic_history')

        synthetic = Schedule.objects.filter(is_synthetic=True, departure_time__lt=timezone.now()).count()
        self.stdout.write(f'Past schedules used: {result["rows"]} (synthetic: {synthetic})')
        self.stdout.write(f'train_rows: {result["train_rows"]}, test_rows: {result["test_rows"]}')
        self.stdout.write(f'baseline_rmse (always average): {result["baseline_rmse"]}')
        self.stdout.write(f'slot_average_rmse (same weekday and hour): {result["slot_average_rmse"]}')
        self.stdout.write(f'model_rmse (Random Forest): {result["model_rmse"]}')