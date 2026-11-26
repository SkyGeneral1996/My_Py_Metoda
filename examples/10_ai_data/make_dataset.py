"""Создаёт воспроизводимый учебный датасет без сторонних библиотек.

Запуск из корня проекта:
    python examples/10_ai_data/make_dataset.py
"""

from __future__ import annotations

import argparse
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "learning_dataset.csv"
RANDOM_STATE = 42

FEATURE_COLUMNS = [
    "age",
    "study_hours",
    "previous_score",
    "sessions_per_week",
    "city",
    "device",
]
TARGET = "completed"
COLUMNS = ["student_id", "event_date", *FEATURE_COLUMNS, TARGET]
CITIES = ("Москва", "Казань", "Новосибирск", "Другой")
DEVICES = ("desktop", "mobile", "tablet")


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def generate_rows(rows: int = 2400, seed: int = RANDOM_STATE) -> list[dict[str, Any]]:
    """Генерирует наблюдения с понятной, но не идеальной связью признаков и цели."""
    if rows < 100:
        raise ValueError("Для учебного датасета нужно не менее 100 строк")

    rng = random.Random(seed)
    result: list[dict[str, Any]] = []
    start_date = date(2026, 1, 1)

    for index in range(rows):
        age = rng.randint(17, 60)
        previous_score = round(_clamp(rng.gauss(72, 14), 25, 99), 1)
        study_hours = round(_clamp(rng.gauss(9, 4), 0.2, 35), 2)
        sessions = rng.randint(1, 12)
        city = rng.choices(CITIES, weights=(0.35, 0.25, 0.25, 0.15), k=1)[0]
        device = rng.choices(DEVICES, weights=(0.55, 0.35, 0.10), k=1)[0]

        # Логит вероятности: часть шума делает задачу реалистичной.
        logit = (
            -7.4
            + 0.045 * previous_score
            + 0.24 * study_hours
            + 0.12 * sessions
            - 0.015 * (age - 30)
            + {"Москва": 0.30, "Казань": 0.15, "Новосибирск": 0.0, "Другой": -0.20}[city]
            + {"desktop": 0.50, "mobile": 0.05, "tablet": 0.20}[device]
        )
        probability = 1.0 / (1.0 + math.exp(-logit))
        completed = int(rng.random() < probability)

        row: dict[str, Any] = {
            "student_id": f"S{index + 1:05d}",
            "event_date": (start_date + timedelta(days=rng.randrange(181))).isoformat(),
            "age": age,
            "study_hours": study_hours,
            "previous_score": previous_score,
            "sessions_per_week": sessions,
            "city": city,
            "device": device,
            TARGET: completed,
        }

        # Пропуски добавляются после вычисления цели: их нельзя использовать как подсказку.
        missing_rates = {
            "age": 0.03,
            "study_hours": 0.03,
            "previous_score": 0.04,
            "sessions_per_week": 0.02,
            "city": 0.01,
            "device": 0.01,
        }
        for column, rate in missing_rates.items():
            if rng.random() < rate:
                row[column] = ""
        result.append(row)

    # Даты перемешаны: временной split нельзя делать по порядку строк.
    rng.shuffle(result)
    return result


def write_dataset(rows: list[dict[str, Any]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=2400, help="количество наблюдений")
    parser.add_argument("--seed", type=int, default=RANDOM_STATE, help="seed генератора")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="путь к CSV")
    args = parser.parse_args()

    rows = generate_rows(rows=args.rows, seed=args.seed)
    write_dataset(rows, args.output)
    positives = sum(row[TARGET] for row in rows)
    print(f"Создан: {args.output}")
    print(f"Строк: {len(rows)}; завершили курс: {positives} ({positives / len(rows):.1%})")
    print(f"Seed: {args.seed}")


if __name__ == "__main__":
    main()
