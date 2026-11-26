"""Чистая логика пакета: её можно проверять без установки."""

from __future__ import annotations


def normalize_name(name: str) -> str:
    """Убирает пробелы по краям и проверяет непустое имя."""
    normalized = name.strip()
    if not normalized:
        raise ValueError("Имя не может быть пустым")
    return normalized


def format_summary(name: str, values: list[int]) -> str:
    """Возвращает короткую сводку по числам."""
    normalized = normalize_name(name)
    if not values:
        return f"{normalized}: чисел нет"
    return (
        f"{normalized}: количество={len(values)}, "
        f"сумма={sum(values)}, минимум={min(values)}, максимум={max(values)}"
    )
