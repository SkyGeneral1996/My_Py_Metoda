"""Тесты API без заранее обученной модели: startup loader подменяется demo Pipeline."""

from __future__ import annotations

import random
import unittest
from typing import Any

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("joblib")
pytest.importorskip("numpy")
pytest.importorskip("pandas")
pytest.importorskip("sklearn")

import pandas as pd
from fastapi.testclient import TestClient
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import app as app_module

FEATURE_COLUMNS = [
    "age",
    "study_hours",
    "previous_score",
    "sessions_per_week",
    "city",
    "device",
]
RANDOM_STATE = 42


def build_demo_pipeline() -> Pipeline:
    """Обучает крошечную модель в памяти; на диск ничего не записывает."""
    rng = random.Random(RANDOM_STATE)
    rows: list[dict[str, Any]] = []
    for index in range(120):
        age = rng.randint(18, 55)
        study_hours = rng.uniform(0, 20)
        previous_score = rng.uniform(30, 100)
        sessions = rng.randint(1, 12)
        rows.append(
            {
                "age": age,
                "study_hours": study_hours,
                "previous_score": previous_score,
                "sessions_per_week": sessions,
                "city": ("Москва", "Казань", "Другой")[index % 3],
                "device": ("desktop", "mobile", "tablet")[index % 3],
                "completed": int(previous_score + 2 * study_hours + sessions > 105),
            }
        )

    frame = pd.DataFrame(rows)
    preprocessing = ColumnTransformer(
        transformers=[
            ("numeric", StandardScaler(), FEATURE_COLUMNS[:4]),
            ("categorical", OneHotEncoder(handle_unknown="ignore"), FEATURE_COLUMNS[4:]),
        ]
    )
    pipeline = Pipeline(
        steps=[
            ("preprocessing", preprocessing),
            ("classifier", LogisticRegression(random_state=RANDOM_STATE, max_iter=1000)),
        ]
    )
    pipeline.fit(frame[FEATURE_COLUMNS], frame["completed"])
    return pipeline


def valid_payload() -> dict[str, Any]:
    return {
        "age": 29,
        "study_hours": 8.5,
        "previous_score": 78.0,
        "sessions_per_week": 4,
        "city": "Москва",
        "device": "desktop",
    }


class TestPredictionAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.original_loader = app_module.load_artifacts
        metadata = {
            "model_version": "test-1.0.0",
            "feature_columns": FEATURE_COLUMNS,
        }
        app_module.load_artifacts = lambda: (build_demo_pipeline(), metadata)
        cls.client = TestClient(app_module.app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        app_module.load_artifacts = cls.original_loader

    def test_health(self) -> None:
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertTrue(body["model_loaded"])
        self.assertEqual(body["model_version"], "test-1.0.0")

    def test_valid_prediction(self) -> None:
        response = self.client.post("/predict", json=valid_payload())
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn(body["predicted_completed"], (0, 1))
        self.assertGreaterEqual(body["completion_probability"], 0.0)
        self.assertLessEqual(body["completion_probability"], 1.0)
        self.assertEqual(body["model_version"], "test-1.0.0")

    def test_unknown_category_is_handled(self) -> None:
        payload = valid_payload()
        payload["city"] = "Новый город"
        response = self.client.post("/predict", json=payload)
        self.assertEqual(response.status_code, 200)

    def test_invalid_requests(self) -> None:
        invalid_payloads: list[dict[str, Any]] = []
        missing_city = valid_payload()
        del missing_city["city"]
        invalid_payloads.append(missing_city)

        extra_field = valid_payload()
        extra_field["future_secret"] = "forbidden"
        invalid_payloads.append(extra_field)

        negative_hours = valid_payload()
        negative_hours["study_hours"] = -1
        invalid_payloads.append(negative_hours)

        blank_device = valid_payload()
        blank_device["device"] = "   "
        invalid_payloads.append(blank_device)

        string_age = valid_payload()
        string_age["age"] = "29"
        invalid_payloads.append(string_age)

        boolean_sessions = valid_payload()
        boolean_sessions["sessions_per_week"] = True
        invalid_payloads.append(boolean_sessions)

        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                response = self.client.post("/predict", json=payload)
                self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main(verbosity=2)
