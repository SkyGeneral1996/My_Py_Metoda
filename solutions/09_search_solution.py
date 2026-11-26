"""Решение задачи по поиску: индекс, линейный и бинарный поиск."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Record:
    title: str
    category: str


def linear_search(items: Sequence[T], target: T) -> int | None:
    for index, item in enumerate(items):
        if item == target:
            return index
    return None


def binary_search(items: Sequence[int], target: int) -> int | None:
    """Искать в заранее отсортированной последовательности целых чисел."""
    low = 0
    high = len(items) - 1
    while low <= high:
        middle = (low + high) // 2
        current = items[middle]
        if current == target:
            return middle
        if current < target:
            low = middle + 1
        else:
            high = middle - 1
    return None


def build_index(records: Sequence[Record]) -> dict[str, list[Record]]:
    index: dict[str, list[Record]] = {}
    for record in records:
        index.setdefault(record.category.casefold(), []).append(record)
    return index


def search_by_category(records: Sequence[Record], category: str) -> list[Record]:
    normalized = category.strip().casefold()
    if not normalized:
        return []
    return build_index(records).get(normalized, [])


def main() -> None:
    numbers = [2, 4, 6, 8, 10, 12]
    print(f"Линейный поиск 8: {linear_search(numbers, 8)}")
    print(f"Бинарный поиск 8: {binary_search(numbers, 8)}")
    print(f"Бинарный поиск 9: {binary_search(numbers, 9)}")

    records = [
        Record("Введение", "Учебник"),
        Record("Работа с файлами", "Учебник"),
        Record("Чек-лист", "Справочник"),
    ]
    print(f"По категории: {[item.title for item in search_by_category(records, 'учебник')]}")


if __name__ == "__main__":
    main()
