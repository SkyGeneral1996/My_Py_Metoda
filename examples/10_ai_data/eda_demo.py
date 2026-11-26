"""Небольшой Exploratory Data Analysis (EDA) учебного датасета."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV = ROOT / "data" / "processed" / "learning_dataset.csv"
TARGET = "completed"
NUMERIC_COLUMNS = ["age", "study_hours", "previous_score", "sessions_per_week"]


def eda(frame: pd.DataFrame) -> None:
    """Печатает ответы на основные вопросы о данных, не меняя исходный файл."""
    print("=== Общая картина ===")
    print(f"Форма: {frame.shape[0]} строк, {frame.shape[1]} колонок")
    print(f"Полных дубликатов: {int(frame.duplicated().sum())}")
    print(f"Повторяющихся student_id: {int(frame['student_id'].duplicated().sum())}")

    print("\n=== Пропуски по колонкам ===")
    print(frame.isna().sum().to_string())

    print("\n=== Распределение цели ===")
    counts = frame[TARGET].value_counts().sort_index()
    print(counts.to_string())
    print("Доля положительного класса:", round(float((frame[TARGET] == 1).mean()), 3))

    print("\n=== Числовые признаки ===")
    print(frame[NUMERIC_COLUMNS].describe().round(2).to_string())

    print("\n=== Корреляция Пирсона с целью (не причинность) ===")
    correlations = frame[NUMERIC_COLUMNS + [TARGET]].corr(numeric_only=True)[TARGET]
    print(correlations.drop(TARGET).round(3).to_string())

    print("\n=== Зависимость цели от города ===")
    city_table = pd.crosstab(frame["city"], frame[TARGET], normalize="index")
    print(city_table.round(3).to_string())

    print("\n=== Зависимость цели от устройства ===")
    device_table = pd.crosstab(frame["device"], frame[TARGET], normalize="index")
    print(device_table.round(3).to_string())

    dates = pd.to_datetime(frame["event_date"], errors="coerce")
    print("\n=== Временной охват ===")
    print(f"С {dates.min().date()} по {dates.max().date()}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="путь к датасету")
    args = parser.parse_args()
    if not args.csv.is_file():
        raise SystemExit(f"Файл не найден: {args.csv}. Сначала запустите make_dataset.py")

    frame = pd.read_csv(args.csv)
    required = {"student_id", "event_date", TARGET, *NUMERIC_COLUMNS, "city", "device"}
    missing = required - set(frame.columns)
    if missing:
        raise SystemExit(f"В CSV не хватает колонок: {sorted(missing)}")
    eda(frame)


if __name__ == "__main__":
    main()
