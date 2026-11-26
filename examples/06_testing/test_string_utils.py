"""Тесты строковых утилит: запуск командой pytest."""

from __future__ import annotations

import pytest

import string_utils


def test_normalize_whitespace_collapses_spaces() -> None:
    # Arrange: подготовляем входные данные.
    source = "  Привет,\n мир!  "

    # Act: выполняем проверяемое действие.
    result = string_utils.normalize_whitespace(source)

    # Assert: сравниваем результат с ожиданием.
    assert result == "Привет, мир!"


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("", ""),
        ("   ", ""),
        ("один два", "один два"),
        ("один\tдва\nтри", "один два три"),
    ],
)
def test_normalize_whitespace_boundaries(source: str, expected: str) -> None:
    assert string_utils.normalize_whitespace(source) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("", True),
        ("А роза упала на лапу Азора", True),
        ("Never odd or even", True),
        ("Привет", False),
    ],
)
def test_palindrome(text: str, expected: bool) -> None:
    assert string_utils.is_palindrome(text) is expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Hello, Python World!", "hello-python-world"),
        ("  Already --- clean  ", "already-clean"),
        ("123", "123"),
        ("", ""),
    ],
)
def test_slugify(text: str, expected: str) -> None:
    assert string_utils.slugify(text) == expected


def test_slugify_rejects_text_without_latin_characters() -> None:
    with pytest.raises(ValueError, match="латинский"):
        string_utils.slugify("Привет")


@pytest.mark.parametrize(
    ("text", "max_length", "expected"),
    [
        ("abc", 3, "abc"),
        ("abcdef", 5, "ab..."),
        ("abcdef", 3, "..."),
        ("abcdef", 0, ""),
        ("abc", 0, ""),
        ("", 5, ""),
    ],
)
def test_truncate_boundaries(text: str, max_length: int, expected: str) -> None:
    result = string_utils.truncate(text, max_length)
    assert result == expected
    assert len(result) <= max_length


def test_truncate_with_custom_suffix() -> None:
    assert string_utils.truncate("abcdef", 4, suffix="…") == "abc…"


@pytest.mark.parametrize("max_length", [-1, True, 1.5])
def test_truncate_rejects_invalid_length(max_length: object) -> None:
    with pytest.raises(ValueError, match="max_length"):
        string_utils.truncate("abc", max_length)  # type: ignore[arg-type]


def test_monkeypatch_changes_default_suffix(monkeypatch: pytest.MonkeyPatch) -> None:
    # monkeypatch временно меняет настройку и восстановит её после теста.
    monkeypatch.setattr(string_utils, "DEFAULT_TRUNCATE_SUFFIX", "…")
    assert string_utils.truncate("abcdef", 5) == "abcd…"


def test_count_words_rejects_non_text() -> None:
    with pytest.raises(TypeError, match="строкой"):
        string_utils.count_words(123)  # type: ignore[arg-type]
