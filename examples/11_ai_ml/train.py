"""Обучает табличный классификатор и сохраняет Pipeline с метаданными.

Запуск из корня проекта:
    python examples/11_ai_ml/train.py
"""

from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "processed" / "learning_dataset.csv"
MODEL_PATH = ROOT / "models" / "learning_model.joblib"
METADATA_PATH = ROOT / "models" / "metadata.json"
RANDOM_STATE = 42
MODEL_VERSION = "1.0.0"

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


def build_pipeline() -> Pipeline:
    """Все преобразования обучаются внутри Pipeline и попадают в joblib-файл."""
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessing = ColumnTransformer(
        transformers=[
            ("numeric", numeric, NUMERIC_COLUMNS),
            ("categorical", categorical, CATEGORICAL_COLUMNS),
        ]
    )
    classifier = LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=RANDOM_STATE,
    )
    return Pipeline(steps=[("preprocessing", preprocessing), ("classifier", classifier)])


def evaluate(y_true: pd.Series, y_pred: np.ndarray, y_probability: np.ndarray) -> dict[str, float]:
    """Считает набор бинарных метрик; положительный класс — completed=1."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, y_probability)),
        "average_precision": float(average_precision_score(y_true, y_probability)),
        "brier_score": float(brier_score_loss(y_true, y_probability)),
    }


def input_schema() -> dict[str, object]:
    """Контракт, который API проверяет с помощью Pydantic."""
    return {
        "type": "object",
        "additionalProperties": False,
        "required": FEATURE_COLUMNS,
        "properties": {
            "age": {"type": "integer", "minimum": 16, "maximum": 80},
            "study_hours": {"type": "number", "minimum": 0, "maximum": 80},
            "previous_score": {"type": "number", "minimum": 0, "maximum": 100},
            "sessions_per_week": {"type": "integer", "minimum": 0, "maximum": 30},
            "city": {"type": "string", "minLength": 1, "maxLength": 40},
            "device": {"type": "string", "minLength": 1, "maxLength": 40},
        },
    }


def main() -> None:
    if not DATA_PATH.is_file():
        raise SystemExit(f"Файл не найден: {DATA_PATH}. Сначала запустите make_dataset.py")

    frame = pd.read_csv(DATA_PATH)
    missing = set([*FEATURE_COLUMNS, TARGET]) - set(frame.columns)
    if missing:
        raise SystemExit(f"В CSV не хватает колонок: {sorted(missing)}")

    X = frame[FEATURE_COLUMNS].copy()
    for column in NUMERIC_COLUMNS:
        X[column] = pd.to_numeric(X[column], errors="coerce")
    for column in CATEGORICAL_COLUMNS:
        X[column] = X[column].astype(object)
        X[column] = X[column].map(lambda value: value.strip() if isinstance(value, str) else value)
        X[column] = X[column].replace("", np.nan)

    y = pd.to_numeric(frame[TARGET], errors="raise")
    if y.isna().any() or not y.isin([0, 1]).all():
        raise SystemExit("Колонка completed должна содержать только 0 и 1 без пропусков")

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        stratify=y,
        random_state=RANDOM_STATE,
    )

    # Кросс-валидация использует только train; test остаётся нетронутым до финальной оценки.
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_scores = cross_val_score(
        build_pipeline(),
        X_train,
        y_train,
        scoring="roc_auc",
        cv=cv,
        n_jobs=1,
    )

    model = build_pipeline()
    model.fit(X_train, y_train)
    probability = model.predict_proba(X_test)[:, 1]
    prediction = model.predict(X_test)
    metrics = evaluate(y_test, prediction, probability)

    # Простой baseline: всегда предсказывать самый частый класс.
    baseline = DummyClassifier(strategy="most_frequent", random_state=RANDOM_STATE)
    baseline.fit(np.zeros((len(X_train), 1)), y_train)
    baseline_prediction = baseline.predict(np.zeros((len(X_test), 1)))
    baseline_probability = baseline.predict_proba(np.zeros((len(X_test), 1)))[:, 1]
    baseline_metrics = evaluate(y_test, baseline_prediction, baseline_probability)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    metadata = {
        "model_name": "course_completion_classifier",
        "model_version": MODEL_VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "task": "binary_classification",
        "positive_class": 1,
        "class_names": ["not_completed", "completed"],
        "threshold": 0.5,
        "random_state": RANDOM_STATE,
        "dataset": {
            "path": str(DATA_PATH.relative_to(ROOT)).replace("\\", "/"),
            "sha256": hashlib.sha256(DATA_PATH.read_bytes()).hexdigest(),
            "rows": len(frame),
        },
        "feature_columns": FEATURE_COLUMNS,
        "numeric_columns": NUMERIC_COLUMNS,
        "categorical_columns": CATEGORICAL_COLUMNS,
        "input_schema": input_schema(),
        "categorical_values": {
            column: sorted(X[column].dropna().astype(str).unique().tolist())
            for column in CATEGORICAL_COLUMNS
        },
        "split": {
            "strategy": "stratified_holdout",
            "test_size": 0.20,
            "train_rows": len(X_train),
            "test_rows": len(X_test),
        },
        "cross_validation": {
            "strategy": "StratifiedKFold",
            "folds": 5,
            "scoring": "roc_auc",
            "scores": [float(score) for score in cv_scores],
            "mean_roc_auc": float(cv_scores.mean()),
            "std_roc_auc": float(cv_scores.std()),
        },
        "metrics_test": metrics,
        "baseline_metrics_test": baseline_metrics,
        "confusion_matrix_test": confusion_matrix(y_test, prediction, labels=[0, 1]).tolist(),
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "artifact": {
            "path": str(MODEL_PATH.relative_to(ROOT)).replace("\\", "/"),
            "format": "joblib",
        },
    }
    METADATA_PATH.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(f"CV ROC-AUC: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
    print(f"Baseline accuracy: {baseline_metrics['accuracy']:.3f}")
    print("Метрики на test:")
    for name, value in metrics.items():
        print(f"  {name}: {value:.3f}")
    print("Confusion matrix [[TN, FP], [FN, TP]]:", metadata["confusion_matrix_test"])
    print(f"Модель: {MODEL_PATH}")
    print(f"Метаданные: {METADATA_PATH}")


if __name__ == "__main__":
    main()
