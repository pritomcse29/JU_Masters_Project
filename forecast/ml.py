import csv
import random
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestRegressor

BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / 'demand_model.joblib'
CSV_PATH = BASE / 'synthetic_demand_data.csv'
HOURS = [6, 8, 10, 13, 16, 18, 20]
DAYS = 240
TRAIN_DAYS = 192


def make_synthetic_data(seed=42):
    # SYNTHETIC (fake) data: not real bookings
    random.seed(seed)
    rows = []
    for day in range(DAYS):
        weekday = day % 7  # Monday = 0
        holiday = 1 if random.random() < 0.08 else 0
        for hour in HOURS:
            seats = 15
            if hour in (6, 8, 16, 18):
                seats += 15
            if weekday in (4, 5):
                seats -= 6
            if holiday:
                seats -= 8
            seats += random.randint(-4, 4)
            seats = max(0, min(40, seats))
            rows.append([day, weekday, hour, holiday, seats])
    return rows


def rmse(actual, predicted):
    total = sum((a - p) ** 2 for a, p in zip(actual, predicted))
    return (total / len(actual)) ** 0.5


def train(save_csv=False):
    rows = make_synthetic_data()
    if save_csv:
        with open(CSV_PATH, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['day', 'weekday', 'hour', 'holiday', 'seats'])
            writer.writerows(rows)

    train_rows = [r for r in rows if r[0] < TRAIN_DAYS]
    test_rows = [r for r in rows if r[0] >= TRAIN_DAYS]

    x_train = [r[1:4] for r in train_rows]
    y_train = [r[4] for r in train_rows]
    x_test = [r[1:4] for r in test_rows]
    y_test = [r[4] for r in test_rows]

    average = sum(y_train) / len(y_train)
    baseline_rmse = rmse(y_test, [average] * len(y_test))

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(x_train, y_train)
    model_rmse = rmse(y_test, model.predict(x_test))

    joblib.dump(model, MODEL_PATH)
    return {
        'train_rows': len(train_rows),
        'test_rows': len(test_rows),
        'baseline_rmse': round(baseline_rmse, 3),
        'model_rmse': round(model_rmse, 3),
    }


def predict(weekday, hour, holiday=0):
    model = joblib.load(MODEL_PATH)
    value = model.predict([[weekday, hour, holiday]])[0]
    return max(0, min(40, round(value)))