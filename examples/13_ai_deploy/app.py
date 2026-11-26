"""FastAPI-сервис для предсказания завершения онлайн-курса.

Запуск из корня проекта после train.py:
    python examples/13_ai_deploy/app.py
"""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any

import joblib
import pandas as pd
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field, field_validator

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "learning_model.joblib"
METADATA_PATH = ROOT / "models" / "metadata.json"
FEATURE_COLUMNS = [
    "age",
    "study_hours",
    "previous_score",
    "sessions_per_week",
    "city",
    "device",
]

model: Any = None
model_metadata: dict[str, Any] = {}


class PredictionRequest(BaseModel):
    """Строгий контракт входа: лишние поля запрещены, диапазоны проверяются."""

    model_config = ConfigDict(extra="forbid", strict=True)

    age: int = Field(ge=16, le=80)
    study_hours: float = Field(ge=0, le=80, allow_inf_nan=False)
    previous_score: float = Field(ge=0, le=100, allow_inf_nan=False)
    sessions_per_week: int = Field(ge=0, le=30)
    city: str = Field(min_length=1, max_length=40)
    device: str = Field(min_length=1, max_length=40)

    @field_validator("city", "device")
    @classmethod
    def strip_category(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("категория не может состоять только из пробелов")
        return cleaned


class PredictionResponse(BaseModel):
    predicted_completed: int
    completion_probability: float = Field(ge=0, le=1)
    label: str
    model_version: str


def load_artifacts() -> tuple[Any, dict[str, Any]]:
    """Загружает модель один раз и проверяет совместимость схемы и версии."""
    if not MODEL_PATH.is_file() or not METADATA_PATH.is_file():
        raise FileNotFoundError(
            "Не найдены models/learning_model.joblib или models/metadata.json. "
            "Сначала запустите examples/11_ai_ml/train.py"
        )

    loaded_model = joblib.load(MODEL_PATH)
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    if not metadata.get("model_version"):
        raise RuntimeError("В metadata.json не указана версия модели")
    if metadata.get("feature_columns") != FEATURE_COLUMNS:
        raise RuntimeError("Схема модели не совпадает со схемой API")
    if metadata.get("input_schema", {}).get("required") != FEATURE_COLUMNS:
        raise RuntimeError("Входная схема модели не совпадает со схемой API")
    if not hasattr(loaded_model, "predict") or not hasattr(loaded_model, "predict_proba"):
        raise RuntimeError("Артефакт не является поддерживаемым классификатором")
    model_features = getattr(loaded_model, "feature_names_in_", None)
    if model_features is None or list(model_features) != FEATURE_COLUMNS:
        raise RuntimeError("Признаки обученной модели не совпадают со схемой API")
    model_classes = list(getattr(loaded_model, "classes_", []))
    if len(model_classes) != 2 or set(model_classes) != {0, 1}:
        raise RuntimeError("Модель должна быть бинарным классификатором с классами 0 и 1")
    return loaded_model, metadata


@asynccontextmanager
async def lifespan(application: FastAPI):
    """FastAPI вызывает этот код при старте и завершении приложения."""
    global model, model_metadata
    model, model_metadata = load_artifacts()
    try:
        yield
    finally:
        model = None
        model_metadata = {}


app = FastAPI(
    title="Course completion predictor",
    version="1.0.0",
    description="Учебный ML-сервис; не предназначен для реальных решений о студентах.",
    lifespan=lifespan,
)


def get_model() -> Any:
    if model is None:
        raise HTTPException(status_code=503, detail="Модель ещё не загружена")
    return model


@app.get("/health")
def health() -> dict[str, Any]:
    """Проверяет готовность процесса, но не качество модели на новых данных."""
    return {
        "status": "ok" if model is not None else "starting",
        "model_loaded": model is not None,
        "model_version": model_metadata.get("model_version"),
    }


@app.post("/predict", response_model=PredictionResponse)
def predict(
    request: PredictionRequest,
    estimator: Annotated[Any, Depends(get_model)],
) -> PredictionResponse:
    features = pd.DataFrame([request.model_dump()], columns=FEATURE_COLUMNS)
    try:
        prediction = int(estimator.predict(features)[0])
        classes = list(estimator.classes_)
        positive_index = classes.index(1)
        probability = float(estimator.predict_proba(features)[0, positive_index])
    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=422, detail="Данные не совместимы с моделью") from error

    return PredictionResponse(
        predicted_completed=prediction,
        completion_probability=probability,
        label="completed" if prediction == 1 else "not_completed",
        model_version=str(model_metadata.get("model_version", "unknown")),
    )


if __name__ == "__main__":
    import uvicorn

    # Локальный адрес по умолчанию; production требует отдельной настройки и защиты.
    uvicorn.run(app, host="127.0.0.1", port=8000)
