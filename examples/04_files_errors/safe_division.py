"""Безопасное деление: понятные ошибки и завершение работы в finally."""

from __future__ import annotations

import math


class InvalidNumberError(ValueError):
    """Передано не число или число не является конечным."""


def _as_finite_number(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise InvalidNumberError(f"{label}: ожидалось число.")
    if isinstance(value, str):
        value = value.strip()
        if not value:
            raise InvalidNumberError(f"{label}: пустая строка.")

    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise InvalidNumberError(f"{label}: не удалось прочитать число {value!r}.") from exc

    if not math.isfinite(number):
        raise InvalidNumberError(f"{label}: значение должно быть конечным.")
    return number


def safe_divide(dividend: object, divisor: object) -> float:
    numerator = _as_finite_number(dividend, "Делимое")
    denominator = _as_finite_number(divisor, "Делитель")
    if denominator == 0:
        raise ZeroDivisionError("Деление на ноль запрещено.")
    return numerator / denominator


def describe_division(dividend: object, divisor: object) -> str:
    try:
        result = safe_divide(dividend, divisor)
    except (InvalidNumberError, ZeroDivisionError) as exc:
        return f"Ошибка: {exc}"
    return f"Результат: {result:g}"


def main() -> None:
    cases = [
        ("10", "4"),
        ("10", "0"),
        ("", "2"),
        ("nan", "2"),
        (True, "2"),
        (1, "-0.0"),
    ]
    for dividend, divisor in cases:
        print(f"{dividend!r} / {divisor!r}")
        try:
            print(f"  {safe_divide(dividend, divisor):g}")
        except (InvalidNumberError, ZeroDivisionError) as exc:
            print(f"  {type(exc).__name__}: {exc}")
        finally:
            print("  Проверка завершена.")


if __name__ == "__main__":
    main()
