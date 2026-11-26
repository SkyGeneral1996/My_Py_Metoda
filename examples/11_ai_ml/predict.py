"""Загружает сохранённую Pipeline и предсказывает завершение курса для CSV."""

from __future__ import annotations

import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "learning_model.joblib"
DEFAULT_INPUT = ROOT / "data" / "processed" / "learning_dataset.csv"
DEFAULT_OUTPUT = ROOT / "data" / "processed" / "predictions.csv"
FEATURE_COLUMNS = [
    "age",
    "study_hours",
    "previous_score",
    "sessions_per_week",
    "city",
    "device",
]


def predict_csv(input_path: Path, output_path: Path | None = None) -> pd.DataFrame:
    if not MODEL_PATH.is_file():
        raise SystemExit(f"Модель не найдена: {MODEL_PATH}. Сначала запустите train.py")
    if not input_path.is_file():
        raise SystemExit(f"Входной CSV не найден: {input_path}")

    frame = pd.read_csv(input_path)
    missing = set(FEATURE_COLUMNS) - set(frame.columns)
    if missing:
        raise SystemExit(f"В входном CSV не хватает признаков: {sorted(missing)}")

    model: Pipeline = joblib.load(MODEL_PATH)
    features = frame[FEATURE_COLUMNS].copy()
    for column in FEATURE_COLUMNS[:4]:
        features[column] = pd.to_numeric(features[column], errors="coerce")
    for column in FEATURE_COLUMNS[4:]:
        features[column] = features[column].astype(object)
        features[column] = features[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )
        features[column] = features[column].replace("", np.nan)

    positive_index = list(model.classes_).index(1)
    probability = model.predict_proba(features)[:, positive_index]
    result = frame.copy()
    result["predicted_completed"] = model.predict(features)
    result["completion_probability"] = probability.round(4)

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        result.to_csv(output_path, index=False, encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="CSV с признаками")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="необязательный CSV результата")
    args = parser.parse_args()

    result = predict_csv(args.input, args.output)
    print(result.to_string(index=False, max_rows=20))
    if len(result) > 20:
        print(f"... ещё строк: {len(result) - 20}")
    print(f"Сохранено: {args.output}")


if __name__ == "__main__":
    main()
