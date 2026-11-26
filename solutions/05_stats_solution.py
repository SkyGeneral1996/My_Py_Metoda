"""Решение задачи: сравнительная статистика нескольких текстов."""

from collections.abc import Iterator


TOKEN_EDGE_PUNCTUATION = ".,!?;:()[]{}\"'—«»…"


def iter_words(text: str) -> Iterator[str]:
    """Лениво выдавать нормализованные слова текста."""
    if not isinstance(text, str):
        raise TypeError("Каждый текст должен быть строкой.")
    for token in text.split():
        word = token.strip(TOKEN_EDGE_PUNCTUATION).casefold()
        if word:
            yield word


def word_frequencies(text: str) -> dict[str, int]:
    """Вернуть словарь частот слов одного текста."""
    frequencies: dict[str, int] = {}
    for word in iter_words(text):
        frequencies[word] = frequencies.get(word, 0) + 1
    return frequencies


def check_limit(limit: int) -> int:
    """Проверить положительный целый лимит."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Лимит должен быть положительным целым числом.")
    return limit


def top_words(text: str, limit: int = 3) -> list[tuple[str, int]]:
    """Вернуть наиболее частые слова с устойчивой сортировкой."""
    limit = check_limit(limit)
    frequencies = word_frequencies(text)
    ordered = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:limit]


def total_characters(*texts: str) -> int:
    """Посчитать символы во всех переданных текстах."""
    total = 0
    for text in texts:
        if not isinstance(text, str):
            raise TypeError("Каждый текст должен быть строкой.")
        total += len(text)
    return total


def summarize_texts(
    *texts: str, limit: int = 3, include_empty: bool = False
) -> list[dict[str, object]]:
    """Сравнить тексты; параметры после *texts задаются только по имени."""
    limit = check_limit(limit)
    summaries: list[dict[str, object]] = []
    for number, text in enumerate(texts, start=1):
        words = list(iter_words(text))
        if not words and not include_empty:
            continue
        average_length = sum(map(len, words)) / len(words) if words else 0.0
        summaries.append(
            {
                "number": number,
                "words": len(words),
                "unique_words": len(set(words)),
                "average_length": round(average_length, 2),
                "top_words": top_words(text, limit),
            }
        )
    return summaries


def format_report(summaries: list[dict[str, object]]) -> str:
    """Превратить готовые сводки в читаемый текст."""
    if not summaries:
        return "Нет непустых текстов для сравнения."
    lines = []
    for summary in summaries:
        lines.append(
            f"Текст {summary['number']}: слов {summary['words']}, "
            f"уникальных {summary['unique_words']}, "
            f"средняя длина {summary['average_length']}; "
            f"частые слова {summary['top_words']}"
        )
    return "\n".join(lines)


def main() -> None:
    """Запустить сравнение двух текстов без ввода."""
    first = "Кот спит. Кот ест. Сон после еды."
    second = "Python и практика. Практика помогает изучать Python."
    texts = (first, second, "")
    print(f"Всего символов: {total_characters(*texts)}")
    summaries = summarize_texts(*texts, limit=2)
    print(format_report(summaries))
    print("\nС учётом пустого текста:")
    print(format_report(summarize_texts(*texts, limit=2, include_empty=True)))

    try:
        top_words(first, limit=0)
    except (TypeError, ValueError) as error:
        print(f"Некорректный лимит обработан: {error}")


if __name__ == "__main__":
    main()
