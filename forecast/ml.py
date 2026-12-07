from pathlib import Path

import joblib
from django.db.models import Count
from django.utils import timezone
from sklearn.ensemble import RandomForestRegressor

from bookings.models import Booking
from transport.models import Schedule

MODEL_PATH = Path(__file__).resolve().parent / 'demand_model.joblib'


class NotEnoughData(Exception):
    pass


def load_history():
    # one row per past schedule: [weekday, hour, confirmed bookings]
    now = timezone.now()
    counts = dict(
        Booking.objects.filter(status='confirmed', schedule__departure_time__lt=now)
        .values('schedule').annotate(n=Count('id')).values_list('schedule', 'n')
    )
    rows = []
    past = Schedule.objects.filter(departure_time__lt=now).order_by('departure_time')
    for schedule_id, departure in past.values_list('id', 'departure_time'):
        local = timezone.localtime(departure)
        rows.append([local.weekday(), local.hour, counts.get(schedule_id, 0)])
    return rows


def rmse(actual, predicted):
    total = sum((a - p) ** 2 for a, p in zip(actual, predicted))
    return (total / len(actual)) ** 0.5


def train(path=None, min_rows=100):
    rows = load_history()
    if len(rows) < min_rows:
        raise NotEnoughData(f'Only {len(rows)} past schedules found, need at least {min_rows}.')

    split = int(len(rows) * 0.8)
    train_rows = rows[:split]
    test_rows = rows[split:]

    x_train = [r[:2] for r in train_rows]
    y_train = [r[2] for r in train_rows]
    x_test = [r[:2] for r in test_rows]
    y_test = [r[2] for r in test_rows]

    average = sum(y_train) / len(y_train)
    mean_rmse = rmse(y_test, [average] * len(y_test))

    slots = {}
    for r in train_rows:
        slots.setdefault((r[0], r[1]), []).append(r[2])
    slot_average = {key: sum(v) / len(v) for key, v in slots.items()}
    slot_rmse = rmse(y_test, [slot_average.get((r[0], r[1]), average) for r in test_rows])

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(x_train, y_train)
    model_rmse = rmse(y_test, model.predict(x_test))

    joblib.dump(model, path or MODEL_PATH)
    return {
        'rows': len(rows),
        'train_rows': len(train_rows),
        'test_rows': len(test_rows),
        'baseline_rmse': round(mean_rmse, 3),
        'slot_average_rmse': round(slot_rmse, 3),
        'model_rmse': round(model_rmse, 3),
    }


def predict(weekday, hour, holiday=0, path=None):
    model = joblib.load(path or MODEL_PATH)
    value = model.predict([[weekday, hour]])[0]
    return max(0, min(40, round(value)))