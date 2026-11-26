"""Первая программа: приветствие и точка входа."""


def greet(name: str) -> str:
    """Вернуть приветствие для непустого имени."""
    if not isinstance(name, str):
        raise TypeError("Имя должно быть строкой.")
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Имя не может быть пустым.")
    return f"Привет, {clean_name}! Добро пожаловать в Python."


def main() -> None:
    """Напечатать два готовых приветствия без запроса ввода."""
    for name in ("мир", "будущий программист"):
        print(greet(name))


if __name__ == "__main__":
    main()
