"""Игра «Угадай число» с демо и необязательным интерактивным режимом."""

import argparse
import random


def play_round(
    secret: int,
    supplied_guesses: list[str] | None = None,
    *,
    lower: int = 1,
    upper: int = 20,
    max_attempts: int = 7,
    input_func=input,
    output_func=print,
) -> bool:
    """Сыграть один раунд и вернуть True при победе.

    При supplied_guesses игра читает готовые ответы, поэтому демонстрация
    не требует клавиатуры. Некорректный ответ не расходует попытку.
    """
    if not lower <= secret <= upper:
        raise ValueError("Загаданное число должно быть внутри диапазона.")
    if max_attempts < 1:
        raise ValueError("Количество попыток должно быть положительным.")

    answers = iter(supplied_guesses) if supplied_guesses is not None else None
    attempts = 0
    output_func(f"Загадано число от {lower} до {upper}.")

    while attempts < max_attempts:
        try:
            if answers is None:
                raw = input_func("Ваш вариант: ")
            else:
                raw = next(answers)
        except StopIteration:
            raise RuntimeError("Демонстрационные варианты закончились.") from None

        try:
            guess = int(raw.strip())
        except (AttributeError, ValueError):
            output_func("Нужно ввести целое число. Попытка не расходуется.")
            continue

        if not lower <= guess <= upper:
            output_func(f"Число должно быть от {lower} до {upper}.")
            continue

        attempts += 1
        if guess == secret:
            output_func(f"Верно! Число найдено за {attempts} попытку(и).")
            return True
        if guess < secret:
            output_func("Загаданное число больше.")
        else:
            output_func("Загаданное число меньше.")

    output_func(f"Попытки закончились. Было загадано число {secret}.")
    return False


def run_demo() -> None:
    """Пройти раунд с заранее заданными ответами."""
    won = play_round(12, ["abc", "10", "15", "12"])
    print(f"Раунд выигран: {won}")


def run_interactive() -> None:
    """Сыграть со случайным числом, запрашивая ответы у пользователя."""
    secret = random.randint(1, 20)
    play_round(secret)


def main() -> None:
    """По умолчанию запустить безопасное демо без ввода."""
    parser = argparse.ArgumentParser(description="Игра «Угадай число».")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="играть с случайным числом и вводом с клавиатуры",
    )
    args = parser.parse_args()
    if args.interactive:
        run_interactive()
    else:
        print("Демонстрационный режим. Для игры добавьте --interactive.")
        run_demo()


if __name__ == "__main__":
    main()
