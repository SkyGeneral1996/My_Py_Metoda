"""Базовые алгоритмы: поиск, сортировка, структуры данных и рекурсия."""

from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


def linear_search(items: Sequence[T], target: T) -> int:
    """Вернуть индекс первого совпадения либо -1, если элемент не найден."""
    for index, item in enumerate(items):
        if item == target:
            return index
    return -1


def binary_search(sorted_numbers: Sequence[int], target: int) -> int:
    """Искать в отсортированной последовательности; вернуть индекс или -1."""
    low = 0
    high = len(sorted_numbers) - 1
    while low <= high:
        middle = (low + high) // 2
        value = sorted_numbers[middle]
        if value == target:
            return middle
        if value < target:
            low = middle + 1
        else:
            high = middle - 1
    return -1


def stable_bubble_sort(records: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Отсортировать пары по первому элементу, не меняя исходный список."""
    result = records.copy()
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if result[index][0] > result[index + 1][0]:
                result[index], result[index + 1] = result[index + 1], result[index]
                swapped = True
        if not swapped:
            break
    return result


def count_words(words: Sequence[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for word in words:
        normalized = word.strip().casefold()
        if normalized:
            counts[normalized] = counts.get(normalized, 0) + 1
    return counts


def common_tags(first: Sequence[str], second: Sequence[str]) -> set[str]:
    return {tag.strip().casefold() for tag in first if tag.strip()} & {
        tag.strip().casefold() for tag in second if tag.strip()
    }


def factorial(number: int) -> int:
    """Учебный рекурсивный факториал для небольших неотрицательных чисел."""
    if isinstance(number, bool) or not isinstance(number, int) or number < 0:
        raise ValueError("Факториал принимает неотрицательное целое число.")
    if number > 100:
        raise ValueError("Для учебной рекурсии число не должно превышать 100.")
    if number <= 1:
        return 1
    return number * factorial(number - 1)


def main() -> None:
    numbers = [1, 3, 5, 7, 9, 11]
    print(f"Линейный поиск 7: индекс {linear_search(numbers, 7)}")
    print(f"Бинарный поиск 7: индекс {binary_search(numbers, 7)}")
    print(f"Поиск отсутствующего 8: {binary_search(numbers, 8)}")

    records = [(2, "вторая"), (1, "первая-A"), (2, "вторая-B"), (1, "первая-B")]
    print(f"Устойчивая сортировка: {stable_bubble_sort(records)}")

    words = ["Python", "и тесты", "python", "тесты"]
    print(f"Частоты слов: {count_words(words)}")
    print(f"Общие теги: {sorted(common_tags(['Python', 'тесты'], ['python', 'ООП']))}")
    print(f"5! = {factorial(5)}")


if __name__ == "__main__":
    main()
