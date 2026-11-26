"""Эталон решения упражнения 18C: метрики и порог без sklearn.

Запуск из корня проекта:
    python solutions/18_evaluation_solution.py
"""

from __future__ import annotations

import math


def _check_binary(y_true: list[int], y_probability: list[float]) -> None:
    if not y_true or len(y_true) != len(y_probability):
        raise ValueError("Списки должны быть непустыми и одинаковой длины")
    if any(label not in (0, 1) for label in y_true):
        raise ValueError("Метки должны быть 0 или 1")
    if any(not math.isfinite(value) or not 0 <= value <= 1 for value in y_probability):
        raise ValueError("Вероятности должны быть конечными числами от 0 до 1")


def confusion_counts(
    y_true: list[int], y_probability: list[float], threshold: float = 0.5
) -> dict[str, int]:
    _check_binary(y_true, y_probability)
    predicted = [int(value >= threshold) for value in y_probability]
    return {
        "tn": sum(actual == 0 and pred == 0 for actual, pred in zip(y_true, predicted)),
        "fp": sum(actual == 0 and pred == 1 for actual, pred in zip(y_true, predicted)),
        "fn": sum(actual == 1 and pred == 0 for actual, pred in zip(y_true, predicted)),
        "tp": sum(actual == 1 and pred == 1 for actual, pred in zip(y_true, predicted)),
    }


def classification_metrics(
    y_true: list[int], y_probability: list[float], threshold: float = 0.5
) -> dict[str, float]:
    counts = confusion_counts(y_true, y_probability, threshold)
    tn, fp, fn, tp = counts["tn"], counts["fp"], counts["fn"], counts["tp"]
    positives = tp + fn
    negatives = tn + fp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / positives if positives else 0.0
    return {
        "accuracy": (tp + tn) / len(y_true),
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "balanced_accuracy": 0.5 * (recall + (tn / negatives if negatives else 0.0)),
    }


def roc_auc(y_true: list[int], y_probability: list[float]) -> float:
    """ROC-AUC через средние ранги; одинаковые вероятности получают средний ранг."""
    _check_binary(y_true, y_probability)
    positives = sum(y_true)
    negatives = len(y_true) - positives
    if not positives or not negatives:
        raise ValueError("ROC-AUC не определён, если присутствует только один класс")

    ordered = sorted(zip(y_probability, y_true), key=lambda pair: pair[0])
    positive_rank_sum = 0.0
    start = 0
    while start < len(ordered):
        end = start + 1
        while end < len(ordered) and ordered[end][0] == ordered[start][0]:
            end += 1
        average_rank = ((start + 1) + end) / 2
        positive_rank_sum += average_rank * sum(label for _, label in ordered[start:end])
        start = end
    return (positive_rank_sum - positives * (positives + 1) / 2) / (positives * negatives)


def average_precision(y_true: list[int], y_probability: list[float]) -> float:
    """Средняя точность на положительных объектах при изменении порога."""
    _check_binary(y_true, y_probability)
    positives = sum(y_true)
    if not positives:
        raise ValueError("Average precision не определён без положительных объектов")

    ordered = sorted(zip(y_probability, y_true), reverse=True)
    cumulative_tp = 0
    cumulative_count = 0
    score = 0.0
    start = 0
    while start < len(ordered):
        end = start + 1
        while end < len(ordered) and ordered[end][0] == ordered[start][0]:
            end += 1
        group_positives = sum(label for _, label in ordered[start:end])
        cumulative_tp += group_positives
        cumulative_count += end - start
        precision_at_rank = cumulative_tp / cumulative_count
        score += (group_positives / positives) * precision_at_rank
        start = end
    return score


def regression_metrics(y_true: list[float], y_predicted: list[float]) -> dict[str, float | None]:
    if not y_true or len(y_true) != len(y_predicted):
        raise ValueError("Списки должны быть непустыми и одинаковой длины")
    errors = [actual - predicted for actual, predicted in zip(y_true, y_predicted)]
    mae = sum(abs(error) for error in errors) / len(errors)
    rmse = math.sqrt(sum(error * error for error in errors) / len(errors))
    mean_actual = sum(y_true) / len(y_true)
    total_sum_squares = sum((actual - mean_actual) ** 2 for actual in y_true)
    residual_sum_squares = sum(error * error for error in errors)
    if total_sum_squares == 0:
        r2 = 1.0 if residual_sum_squares == 0 else None
    else:
        r2 = 1 - residual_sum_squares / total_sum_squares
    return {"mae": mae, "rmse": rmse, "r2": r2}


def choose_threshold_by_f1(
    y_true: list[int], y_probability: list[float], candidates: list[float]
) -> float:
    """Порог выбирается на validation, а не на test."""
    return max(
        candidates,
        key=lambda threshold: classification_metrics(y_true, y_probability, threshold)["f1"],
    )


def main() -> None:
    validation_true = [0, 0, 1, 0, 1, 1, 0, 1]
    validation_probability = [0.10, 0.45, 0.40, 0.20, 0.85, 0.70, 0.30, 0.60]
    candidates = [0.20, 0.30, 0.40, 0.50, 0.60, 0.70]
    threshold = choose_threshold_by_f1(validation_true, validation_probability, candidates)
    print("Порог, выбранный на validation:", threshold)
    print("Validation metrics:", classification_metrics(validation_true, validation_probability, threshold))
    print("Validation ROC-AUC:", round(roc_auc(validation_true, validation_probability), 3))
    print("Validation AP:", round(average_precision(validation_true, validation_probability), 3))

    # Test используется только после фиксации порога.
    test_true = [0, 1, 1, 0, 1]
    test_probability = [0.15, 0.55, 0.90, 0.35, 0.65]
    print("Test metrics:", classification_metrics(test_true, test_probability, threshold))
    print("Regression metrics:", regression_metrics([2.0, 4.0, 6.0], [2.5, 3.5, 5.0]))


if __name__ == "__main__":
    main()
