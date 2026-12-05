from django.core.management.base import BaseCommand

from forecast.ml import train


class Command(BaseCommand):
    help = 'Train demand model on SYNTHETIC data'

    def handle(self, *args, **options):
        result = train(save_csv=True)
        self.stdout.write('NOTE: data is synthetic (fake)')
        for key, value in result.items():
            self.stdout.write(f'{key}: {value}')