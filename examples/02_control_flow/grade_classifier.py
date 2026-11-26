"""Классификация оценки по целому баллу от 0 до 100."""


def classify_score(score: int) -> str:
    """Вернуть словесную оценку для корректного балла."""
    if isinstance(score, bool) or not isinstance(score, int):
        raise TypeError("Балл должен быть целым числом.")
    if not 0 <= score <= 100:
        raise ValueError("Балл должен находиться в диапазоне от 0 до 100.")

    if score >= 90:
        return "отлично"
    if score >= 75:
        return "хорошо"
    if score >= 60:
        return "удовлетворительно"
    return "неудовлетворительно"


def parse_score(raw: str) -> int:
    """Прочитать балл из строки на границе ввода."""
    if not isinstance(raw, str):
        raise TypeError("Для разбора балла ожидалась строка.")
    cleaned = raw.strip()
    if not cleaned:
        raise ValueError("Балл не может быть пустым.")
    try:
        return int(cleaned)
    except ValueError:
        raise ValueError(f"{raw!r} не является целым числом.") from None


def describe_score(raw: str) -> str:
    """Преобразовать введённый текст и сформировать понятный результат."""
    try:
        score = parse_score(raw)
        return f"{score} баллов — {classify_score(score)}"
    except (TypeError, ValueError) as error:
        return f"{raw!r} — ошибка: {error}"


def main() -> None:
    """Показать классификацию без запроса данных у пользователя."""
    for raw in ("100", "90", "89", "75", "74", "60", "59", "0", "101", "-1", "abc"):
        print(describe_score(raw))


if __name__ == "__main__":
    main()
