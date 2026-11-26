"""Небольшие строковые функции с явными граничными условиями."""

from __future__ import annotations

import re
import unicodedata

DEFAULT_TRUNCATE_SUFFIX = "..."


def _require_text(text: object, label: str = "Текст") -> str:
    if not isinstance(text, str):
        raise TypeError(f"{label} должен быть строкой.")
    return text


def normalize_whitespace(text: str) -> str:
    """Убрать лишние пробелы, сохранив единичные разделители слов."""
    clean = _require_text(text)
    return " ".join(clean.split())


def is_palindrome(text: str) -> bool:
    """Проверить палиндром без учёта регистра, пробелов и пунктуации."""
    clean = _require_text(text)
    letters = [character.casefold() for character in clean if character.isalnum()]
    return letters == letters[::-1]


def slugify(text: str) -> str:
    """Подготовить латинский текст для части URL."""
    clean = _require_text(text)
    normalized = unicodedata.normalize("NFKD", clean).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")
    if not slug and clean.strip():
        raise ValueError("Для slug нужен хотя бы один латинский символ или цифра.")
    return slug


def count_words(text: str) -> int:
    clean = _require_text(text)
    return len(clean.split())


def truncate(text: str, max_length: int, suffix: str | None = None) -> str:
    """Обрезать строку так, чтобы итоговая длина не превышала max_length."""
    clean = _require_text(text)
    ending = DEFAULT_TRUNCATE_SUFFIX if suffix is None else _require_text(suffix, "Суффикс")
    if isinstance(max_length, bool) or not isinstance(max_length, int) or max_length < 0:
        raise ValueError("max_length должен быть неотрицательным целым числом.")
    if max_length == 0:
        return ""
    if len(clean) <= max_length:
        return clean
    if len(ending) >= max_length:
        return ending[:max_length]
    return clean[: max_length - len(ending)] + ending


def main() -> None:
    print(normalize_whitespace("  много   лишних\tпробелов\n"))
    print(f"Палиндром: {is_palindrome('А роза упала на лапу Азора')}")
    print(f"Slug: {slugify('Hello, Python World!')}")
    print(f"Слов: {count_words('Раз два три')}")
    print(f"Короткая строка: {truncate('коротко', 20)}")
    print(f"Обрезанная строка: {truncate('очень длинная строка', 10)}")


if __name__ == "__main__":
    main()
