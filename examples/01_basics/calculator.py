"""Калькулятор с демонстрационным и необязательным интерактивным режимами."""

import argparse
import math


OPERATIONS = ("+", "-", "*", "/")


def calculate(left: float, right: float, operation: str) -> float:
    """Выполнить одну арифметическую операцию над конечными числами."""
    if (
        isinstance(left, bool)
        or isinstance(right, bool)
        or not isinstance(left, (int, float))
        or not isinstance(right, (int, float))
    ):
        raise TypeError("Операнды должны быть числами.")
    if not math.isfinite(left) or not math.isfinite(right):
        raise ValueError("Числа должны быть конечными.")
    if operation not in OPERATIONS:
        raise ValueError("Неизвестная операция. Доступны: +, -, *, /.")
    if operation == "+":
        return left + right
    if operation == "-":
        return left - right
    if operation == "*":
        return left * right
    if right == 0:
        raise ZeroDivisionError("На ноль делить нельзя.")
    return left / right


def read_number(prompt: str) -> float:
    """Повторять запрос до ввода одного конечного числа."""
    while True:
        raw = input(prompt)
        try:
            number = float(raw.strip())
            if not math.isfinite(number):
                raise ValueError
            return number
        except ValueError:
            print("Ошибка: введите число, например 12 или 3.5.")


def run_demo() -> None:
    """Показать работу калькулятора без ввода с клавиатуры."""
    demonstrations = (
        (12.0, 5.0, "+"),
        (12.0, 5.0, "-"),
        (12.0, 5.0, "*"),
        (12.0, 5.0, "/"),
        (12.0, 0.0, "/"),
        (12.0, 5.0, "%"),
    )
    for left, right, operation in demonstrations:
        try:
            result = calculate(left, right, operation)
            print(f"{left:g} {operation} {right:g} = {result:g}")
        except (TypeError, ValueError, ZeroDivisionError) as error:
            print(f"{left:g} {operation} {right:g} -> ошибка: {error}")


def run_interactive() -> None:
    """Работать с пользователем до команды выхода или прерывания."""
    print("Калькулятор. Команды выхода: q, quit, выход.")
    try:
        while True:
            operation = input("Операция (+, -, *, /): ").strip()
            if operation.lower() in {"q", "quit", "выход"}:
                print("До свидания!")
                return
            if operation not in OPERATIONS:
                print("Ошибка: доступны операции +, -, *, /.")
                continue
            try:
                left = read_number("Первое число: ")
                right = read_number("Второе число: ")
                result = calculate(left, right, operation)
                print(f"Результат: {result:g}")
            except (TypeError, ValueError, ZeroDivisionError) as error:
                print(f"Ошибка: {error}")
    except (EOFError, KeyboardInterrupt):
        print("\nРабота завершена.")


def main() -> None:
    """Выбрать режим по необязательному аргументу командной строки."""
    parser = argparse.ArgumentParser(description="Простой калькулятор на Python.")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="запрашивать числа у пользователя",
    )
    args = parser.parse_args()
    if args.interactive:
        run_interactive()
    else:
        print("Демонстрационный режим. Для ввода добавьте --interactive.")
        run_demo()


if __name__ == "__main__":
    main()
