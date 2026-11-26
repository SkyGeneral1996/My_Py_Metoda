"""Небольшой складской учёт на словаре."""


def validate_name(name: str) -> str:
    """Проверить и нормализовать название товара."""
    if not isinstance(name, str):
        raise TypeError("Название товара должно быть строкой.")
    cleaned = " ".join(name.split())
    if not cleaned:
        raise ValueError("Название товара не может быть пустым.")
    return cleaned


def validate_quantity(quantity: int) -> int:
    """Проверить, что количество — неотрицательное целое число."""
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise TypeError("Количество должно быть целым числом.")
    if quantity < 0:
        raise ValueError("Количество не может быть отрицательным.")
    return quantity


def add_item(inventory: dict[str, int], name: str, quantity: int = 1) -> None:
    """Добавить товар или увеличить его количество."""
    clean_name = validate_name(name)
    clean_quantity = validate_quantity(quantity)
    inventory[clean_name] = inventory.get(clean_name, 0) + clean_quantity


def remove_item(
    inventory: dict[str, int], name: str, quantity: int = 1
) -> None:
    """Списать товар и удалить ключ, если остаток стал нулевым."""
    clean_name = validate_name(name)
    clean_quantity = validate_quantity(quantity)
    if clean_name not in inventory:
        raise KeyError(f"Товар {clean_name!r} отсутствует на складе.")
    if clean_quantity > inventory[clean_name]:
        raise ValueError("Нельзя списать больше, чем есть на складе.")
    inventory[clean_name] -= clean_quantity
    if inventory[clean_name] == 0:
        del inventory[clean_name]


def low_stock(inventory: dict[str, int], threshold: int = 3) -> dict[str, int]:
    """Вернуть товары с количеством не больше порога."""
    threshold = validate_quantity(threshold)
    return {
        name: quantity
        for name, quantity in inventory.items()
        if quantity <= threshold
    }


def total_units(inventory: dict[str, int]) -> int:
    """Посчитать общее количество единиц товаров."""
    return sum(inventory.values())


def format_inventory(inventory: dict[str, int]) -> str:
    """Сформировать отчёт с товарами в алфавитном порядке."""
    if not inventory:
        return "Склад пуст."
    lines = ["Склад:"]
    for name in sorted(inventory):
        lines.append(f"- {name}: {inventory[name]} шт.")
    return "\n".join(lines)


def main() -> None:
    """Показать операции со складом без ввода с клавиатуры."""
    inventory = {"Карандаш": 2, "Тетрадь": 10}
    print(format_inventory(inventory))

    add_item(inventory, "Карандаш", 3)
    add_item(inventory, "Ручка")
    print("\nПосле пополнения:")
    print(format_inventory(inventory))

    remove_item(inventory, "Ручка")
    remove_item(inventory, "Карандаш", 2)
    print("\nПосле списания:")
    print(format_inventory(inventory))
    print(f"Всего единиц: {total_units(inventory)}")
    print(f"Мало на складе (не больше 3): {low_stock(inventory)}")

    try:
        remove_item(inventory, "Тетрадь", 100)
    except (KeyError, TypeError, ValueError) as error:
        print(f"Некорректная операция отклонена: {error}")


if __name__ == "__main__":
    main()
