"""Аргументы, области видимости, lambda и генераторы на одном примере."""

import math


def average(*numbers: float) -> float:
    """Посчитать среднее переданных чисел; *numbers собирает кортеж."""
    if not numbers:
        raise ValueError("Нужно передать хотя бы одно число.")
    if any(isinstance(number, bool) for number in numbers):
        raise TypeError("Логические значения не считаются числами.")
    if any(not isinstance(number, (int, float)) for number in numbers):
        raise TypeError("Все аргументы должны быть числами.")
    if any(not math.isfinite(number) for number in numbers):
        raise ValueError("Все числа должны быть конечными.")
    return sum(numbers) / len(numbers)


def build_profile(name: str, **details: object) -> dict[str, object]:
    """Собрать профиль; **details собирает именованные поля в словарь."""
    if not isinstance(name, str):
        raise TypeError("Имя должно быть строкой.")
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Имя не может быть пустым.")
    profile: dict[str, object] = {"name": clean_name}
    profile.update(details)
    return profile


def make_counter(start: int = 0):
    """Создать замыкание, которое хранит своё изменяемое состояние."""
    if isinstance(start, bool) or not isinstance(start, int):
        raise TypeError("Начальное значение должно быть целым числом.")
    count = start

    def increment(step: int = 1) -> int:
        nonlocal count
        if isinstance(step, bool) or not isinstance(step, int):
            raise TypeError("Шаг должен быть целым числом.")
        count += step
        return count

    return increment


def even_squares(limit: int):
    """По одному возвращать квадраты чётных чисел, не создавая список."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("Предел должен быть неотрицательным целым числом.")
    for number in range(limit):
        if number % 2 == 0:
            yield number * number


def sort_words(words: list[str]) -> list[str]:
    """Сортировать по убыванию длины, затем по алфавиту."""
    return sorted(words, key=lambda word: (-len(word), word.casefold()))


def main() -> None:
    """Продемонстрировать приёмы из главы о функциях."""
    print(f"average(2, 4, 9) = {average(2, 4, 9)}")
    print(f"Профиль: {build_profile('Анна', city='Казань', active=True)}")
    print(f"Ещё один профиль: {build_profile('Илья', city='Тула')}")

    counter = make_counter(10)
    print(f"Счётчик: {counter()}, затем {counter(5)}, затем {counter()}")

    words = ["кот", "слон", "ёж", "бегемот"]
    print(f"Сортировка lambda: {sort_words(words)}")

    generator = even_squares(7)
    print(f"Тип генератора: {type(generator).__name__}")
    print(f"Первое значение: {next(generator)}")
    print(f"Остальные значения: {list(generator)}")

    try:
        average()
    except (TypeError, ValueError) as error:
        print(f"Пустой набор чисел обработан: {error}")


if __name__ == "__main__":
    main()
