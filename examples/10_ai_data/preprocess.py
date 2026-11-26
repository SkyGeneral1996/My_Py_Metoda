"""Очистка датасета до обучения.

Пропуски признаков намеренно не заполняются: медиана и мода будут обучены
внутри sklearn Pipeline только на тренировочной части.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data" / "processed" / "learning_dataset.csv"
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "learning_dataset_clean.csv"

FEATURE_COLUMNS = [
    "age",
    "study_hours",
    "previous_score",
    "sessions_per_week",
    "city",
    "device",
]
NUMERIC_COLUMNS = FEATURE_COLUMNS[:4]
CATEGORICAL_COLUMNS = FEATURE_COLUMNS[4:]
TARGET = "completed"
REQUIRED_COLUMNS = {"student_id", "event_date", *FEATURE_COLUMNS, TARGET}
PLAUSIBLE_RANGES = {
    "age": (16, 80),
    "study_hours": (0, 80),
    "previous_score": (0, 100),
    "sessions_per_week": (0, 30),
}


def clean_dataset(frame: pd.DataFrame) -> pd.DataFrame:
    """Проверяет схему, удаляет дубликаты и помечает невозможные значения пропусками."""
    missing_columns = REQUIRED_COLUMNS - set(frame.columns)
    if missing_columns:
        raise ValueError(f"В датасете не хватает колонок: {sorted(missing_columns)}")

    clean = frame.copy()
    clean["event_date"] = pd.to_datetime(clean["event_date"], errors="raise")
    if clean["event_date"].isna().any():
        raise ValueError("event_date не может быть пустым")
    clean["student_id"] = clean["student_id"].astype("string").str.strip()
    if clean["student_id"].isna().any() or clean["student_id"].eq("").any():
        raise ValueError("student_id не может быть пустым")

    for column in NUMERIC_COLUMNS:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")
        low, high = PLAUSIBLE_RANGES[column]
        # Это проверка предметной области, а не автоматическое удаление выбросов.
        clean.loc[~clean[column].between(low, high), column] = pd.NA

    for column in CATEGORICAL_COLUMNS:
        clean[column] = clean[column].astype("string").str.strip()
        clean.loc[clean[column].eq(""), column] = pd.NA

    clean[TARGET] = pd.to_numeric(clean[TARGET], errors="raise")
    if clean[TARGET].isna().any() or not clean[TARGET].isin([0, 1]).all():
        raise ValueError("completed должен содержать только 0 и 1 без пропусков")

    # У одного студента оставляем последнюю запись: она содержит актуальное состояние.
    clean = clean.sort_values(["student_id", "event_date"], kind="stable")
    clean = clean.drop_duplicates(subset="student_id", keep="last")
    return clean.sort_values(["event_date", "student_id"], kind="stable").reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="исходный CSV")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="очищенный CSV")
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"Файл не найден: {args.input}. Сначала запустите make_dataset.py")
    original = pd.read_csv(args.input)
    clean = clean_dataset(original)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(args.output, index=False, encoding="utf-8")
    print(f"Исходных строк: {len(original)}; после очистки: {len(clean)}")
    print(f"Пропуски признаков сохранены для Pipeline: {int(clean[FEATURE_COLUMNS].isna().sum().sum())}")
    print(f"Сохранено: {args.output}")


if __name__ == "__main__":
    main()
