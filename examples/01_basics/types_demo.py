"""Базовые типы, преобразование строк и изменяемость."""

import math


def parse_integer(raw: str) -> int:
    """Преобразовать строку в целое число и проверить её содержимое."""
    if not isinstance(raw, str):
        raise TypeError("Ожидалась строка с целым числом.")
    cleaned = raw.strip()
    if not cleaned:
        raise ValueError("Строка не должна быть пустой.")
    try:
        return int(cleaned)
    except ValueError:
        raise ValueError(f"Не удалось прочитать целое число: {raw!r}.") from None


def change_number(value: int) -> int:
    """Показать, что локальное целое число заменяется новым значением."""
    value += 1
    print(f"Внутри change_number: {value}")
    return value


def change_list(items: list[int]) -> None:
    """Изменить переданный список на месте."""
    items.append(4)
    print(f"Внутри change_list: {items}")


def show_truthiness() -> None:
    """Показать, как непустые и пустые значения используются в if."""
    values = (0, 1, "", "Python", [], [1], None)
    for value in values:
        result = "истина" if value else "ложь"
        print(f"{value!r:>10} -> {result}")


def main() -> None:
    """Запустить неинтерактивную демонстрацию базовых типов."""
    integer = 42
    real = 3.5
    text = "Python"
    flag = True
    empty = None

    for value in (integer, real, text, flag, empty):
        print(f"{value!r}: тип {type(value).__name__}")

    print("\nПреобразование строк:")
    for raw in ("42", "  -7 ", "abc", ""):
        try:
            number = parse_integer(raw)
            print(f"{raw!r} -> {number}, {type(number).__name__}")
        except (TypeError, ValueError) as error:
            print(f"{raw!r} -> ошибка: {error}")

    print(f"\nfloat('2.5') * 2 = {float('2.5') * 2}")
    print(f"str(123) + '!' = {str(123) + '!'}")
    print(f"math.isfinite(float('nan')) = {math.isfinite(float('nan'))}")

    print("\nИстинность значений:")
    show_truthiness()

    print("\nНеизменяемое число:")
    original_number = 5
    changed_number = change_number(original_number)
    print(f"После вызова: {original_number}; результат: {changed_number}")

    print("\nИзменяемый список:")
    original_list = [1, 2, 3]
    change_list(original_list)
    print(f"После вызова: {original_list}")


if __name__ == "__main__":
    main()
