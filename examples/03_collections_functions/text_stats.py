"""Статистика текста: слова, символы и самые частые слова."""

import argparse


TOKEN_EDGE_PUNCTUATION = ".,!?;:()[]{}\"'—«»…"


def extract_words(text: str) -> list[str]:
    """Разбить текст на слова и убрать знаки по краям токенов."""
    if not isinstance(text, str):
        raise TypeError("Текст должен быть строкой.")
    words = []
    for token in text.split():
        word = token.strip(TOKEN_EDGE_PUNCTUATION).casefold()
        if word:
            words.append(word)
    return words


def count_frequencies(words: list[str]) -> dict[str, int]:
    """Посчитать, сколько раз встречается каждое слово."""
    frequencies = {}
    for word in words:
        frequencies[word] = frequencies.get(word, 0) + 1
    return frequencies


def most_common_words(words: list[str], limit: int = 3) -> list[tuple[str, int]]:
    """Вернуть самые частые слова; при равенстве сортировать по алфавиту."""
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("Лимит должен быть положительным целым числом.")
    frequencies = count_frequencies(words)
    ordered = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:limit]


def analyze_text(text: str) -> dict[str, object]:
    """Собрать простую статистику, корректно обрабатывая пустой текст."""
    if not isinstance(text, str):
        raise TypeError("Текст должен быть строкой.")
    words = extract_words(text)
    total_length = sum(len(word) for word in words)
    average_length = total_length / len(words) if words else 0.0
    return {
        "characters": len(text),
        "non_space_characters": sum(not char.isspace() for char in text),
        "words": len(words),
        "unique_words": len(set(words)),
        "average_word_length": round(average_length, 2),
        "top_words": most_common_words(words),
    }


def main() -> None:
    """Показать статистику примера и пустого текста без ввода."""
    parser = argparse.ArgumentParser(description="Подсчёт статистики текста.")
    parser.add_argument(
        "text",
        nargs="*",
        help="необязательный текст; если не задан, используется пример",
    )
    args = parser.parse_args()
    sample = (
        "Python делает программы понятными. Изучать Python полезно, "
        "а практика делает знания прочными. Python — это практика!"
    )
    text = " ".join(args.text) if args.text else sample
    stats = analyze_text(text)

    print(f"Текст: {text}")
    print(f"Символов вместе с пробелами: {stats['characters']}")
    print(f"Символов без пробельных: {stats['non_space_characters']}")
    print(f"Слов: {stats['words']}")
    print(f"Уникальных слов: {stats['unique_words']}")
    print(f"Средняя длина слова: {stats['average_word_length']}")
    print(f"Самые частые слова: {stats['top_words']}")
    print(f"Пустой текст: {analyze_text('')}")


if __name__ == "__main__":
    main()
