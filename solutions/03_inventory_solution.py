"""Решение задачи по складскому словарю: приход, расход и поиск."""


def clean_item_name(name: str) -> str:
    """Убрать лишние пробелы и проверить название товара."""
    if not isinstance(name, str):
        raise TypeError("Название должно быть строкой.")
    result = " ".join(name.split())
    if not result:
        raise ValueError("Название не может быть пустым.")
    return result


def check_quantity(quantity: int, *, allow_zero: bool = False) -> int:
    """Проверить количество в зависимости от характера операции."""
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise TypeError("Количество должно быть целым числом.")
    minimum = 0 if allow_zero else 1
    if quantity < minimum:
        raise ValueError(f"Количество должно быть не меньше {minimum}.")
    return quantity


def apply_operation(
    stock: dict[str, int], operation: str, item: str, quantity: int
) -> None:
    """Выполнить receive (приход) или issue (расход)."""
    name = clean_item_name(item)
    amount = check_quantity(quantity)
    if operation == "receive":
        stock[name] = stock.get(name, 0) + amount
        return
    if operation == "issue":
        if name not in stock:
            raise KeyError(f"Товар {name!r} не найден.")
        if stock[name] < amount:
            raise ValueError("На складе недостаточно товара.")
        stock[name] -= amount
        if stock[name] == 0:
            del stock[name]
        return
    raise ValueError("Неизвестная операция: доступны receive и issue.")


def find_items(stock: dict[str, int], query: str) -> dict[str, int]:
    """Найти товары по части названия без учёта регистра."""
    if not isinstance(query, str):
        raise TypeError("Поисковый запрос должен быть строкой.")
    needle = query.strip().casefold()
    if not needle:
        raise ValueError("Поисковый запрос не может быть пустым.")
    return {
        name: quantity
        for name, quantity in stock.items()
        if needle in name.casefold()
    }


def build_report(stock: dict[str, int]) -> str:
    """Собрать нумерованный отчёт и общий остаток."""
    lines = ["Отчёт по складу"]
    for number, (name, quantity) in enumerate(sorted(stock.items()), start=1):
        lines.append(f"{number}. {name}: {quantity} шт.")
    lines.append(f"Позиций: {len(stock)}; единиц: {sum(stock.values())}")
    return "\n".join(lines)


def main() -> None:
    """Проверить решение на готовом наборе операций."""
    stock: dict[str, int] = {}
    operations = (
        ("receive", "Бумага", 20),
        ("receive", "Папка", 5),
        ("issue", "Бумага", 3),
        ("receive", "Папка", 2),
    )
    for operation, item, quantity in operations:
        apply_operation(stock, operation, item, quantity)
        print(f"Выполнено: {operation}, {item}, {quantity}.")

    print(f"\nПоиск по слову «пап»: {find_items(stock, 'пап')}")
    print(f"\n{build_report(stock)}")

    invalid_operations = (
        ("issue", "Бумага", 100),
        ("receive", "Папка", -1),
        ("delete", "Папка", 1),
    )
    for operation, item, quantity in invalid_operations:
        try:
            apply_operation(stock, operation, item, quantity)
        except (KeyError, TypeError, ValueError) as error:
            print(f"Отклонено: {operation}: {error}")


if __name__ == "__main__":
    main()
