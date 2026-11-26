"""Проверка учебного CSV стандартной библиотекой.

Запуск из корня проекта:
    python examples/11_ai_ml/data_checks.py
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV = ROOT / "data" / "processed" / "learning_dataset.csv"

REQUIRED_COLUMNS = {
    "student_id",
    "event_date",
    "age",
    "study_hours",
    "previous_score",
    "sessions_per_week",
    "city",
    "device",
    "completed",
}
NUMERIC_RANGES = {
    "age": (16, 80),
    "study_hours": (0, 80),
    "previous_score": (0, 100),
    "sessions_per_week": (0, 30),
}
CATEGORICAL_VALUES = {
    "city": {"Москва", "Казань", "Новосибирск", "Другой"},
    "device": {"desktop", "mobile", "tablet"},
}


def validate_csv(path: Path) -> list[str]:
    """Возвращает список ошибок; пустой список означает корректный файл."""
    errors: list[str] = []
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        columns = set(reader.fieldnames or [])
        missing_columns = REQUIRED_COLUMNS - columns
        if missing_columns:
            return [f"Нет колонок: {', '.join(sorted(missing_columns))}"]

        rows = list(reader)

    if not rows:
        return ["CSV не содержит наблюдений"]

    identifiers: list[str] = []
    labels: Counter[int] = Counter()
    for line_number, row in enumerate(rows, start=2):
        if None in row:
            errors.append(f"Строка {line_number}: лишние значения после последней колонки")
            continue
        missing_cells = [column for column in REQUIRED_COLUMNS if row.get(column) is None]
        if missing_cells:
            errors.append(
                f"Строка {line_number}: не хватает значений в {', '.join(sorted(missing_cells))}"
            )
            continue

        identifier = row["student_id"].strip()
        identifiers.append(identifier)
        try:
            date.fromisoformat(row["event_date"].strip())
        except ValueError:
            errors.append(f"Строка {line_number}: некорректная дата")

        try:
            label = int(row["completed"])
        except ValueError:
            errors.append(f"Строка {line_number}: completed не является целым числом")
        else:
            if label not in (0, 1):
                errors.append(f"Строка {line_number}: completed должен быть 0 или 1")
            else:
                labels[label] += 1

        for column, (low, high) in NUMERIC_RANGES.items():
            raw_value = row[column].strip()
            if not raw_value:
                continue
            try:
                value = float(raw_value)
            except ValueError:
                errors.append(f"Строка {line_number}: {column} не является числом")
                continue
            if not math.isfinite(value) or not low <= value <= high:
                errors.append(
                    f"Строка {line_number}: {column}={value} вне диапазона [{low}, {high}]"
                )

        for column, allowed in CATEGORICAL_VALUES.items():
            value = row[column].strip()
            if value and value not in allowed:
                errors.append(f"Строка {line_number}: неизвестная категория {column}={value!r}")

    duplicates = [value for value, count in Counter(identifiers).items() if count > 1]
    if duplicates:
        errors.append(f"Повторяющиеся student_id: {len(duplicates)}")
    if any(not value for value in identifiers):
        errors.append("Встречаются пустые student_id")

    return errors


def print_summary(path: Path) -> None:
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    labels = Counter(row["completed"] for row in rows)
    print(f"Файл: {path}")
    print(f"Строк: {len(rows)}; колонок: {len(rows[0])}")
    print(f"Метки: 0={labels['0']}, 1={labels['1']}")
    for column in (*NUMERIC_RANGES, *CATEGORICAL_VALUES):
        missing = sum(not row[column].strip() for row in rows)
        print(f"Пропуски {column}: {missing} ({missing / len(rows):.1%})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="проверяемый CSV")
    args = parser.parse_args()

    if not args.csv.is_file():
        raise SystemExit(f"Файл не найден: {args.csv}. Сначала запустите make_dataset.py")
    errors = validate_csv(args.csv)
    if errors:
        print("Проверка не пройдена:")
        for error in errors[:20]:
            print(f"- {error}")
        raise SystemExit(1)

    print_summary(args.csv)
    print("Проверка пройдена: структура и базовые ограничения корректны.")


if __name__ == "__main__":
    main()
