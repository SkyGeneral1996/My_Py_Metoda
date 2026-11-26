"""Банковский счёт: инкапсуляция, property, наследование и магические методы."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

Money = Decimal | int | str
KOPECK = Decimal("0.01")


class InvalidAmountError(ValueError):
    """Сумма не является корректным неотрицательным денежным значением."""


class InsufficientFundsError(ValueError):
    """На счёте недостаточно денег для снятия."""


def _parse_money(value: Money) -> Decimal:
    if isinstance(value, bool):
        raise InvalidAmountError("Логическое значение нельзя использовать как сумму.")
    try:
        amount = Decimal(str(value))
        rounded = amount.quantize(KOPECK)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise InvalidAmountError(f"Некорректная сумма: {value!r}.") from exc
    if not amount.is_finite() or amount < 0:
        raise InvalidAmountError("Сумма должна быть конечной и неотрицательной.")
    if amount != rounded:
        raise InvalidAmountError("В сумме не может быть больше двух знаков после запятой.")
    return rounded


class BankAccount:
    def __init__(self, owner: str, initial_balance: Money = "0") -> None:
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Владелец счёта должен быть указан.")
        if len(owner.strip()) > 100:
            raise ValueError("Имя владельца слишком длинное.")
        self.owner = owner.strip()
        self._balance = _parse_money(initial_balance)

    @property
    def balance(self) -> Decimal:
        """Баланс можно читать, но нельзя произвольно перезаписать."""
        return self._balance

    def deposit(self, amount: Money) -> Decimal:
        value = _parse_money(amount)
        self._balance += value
        return self._balance

    def withdraw(self, amount: Money) -> Decimal:
        value = _parse_money(amount)
        if value > self._balance:
            raise InsufficientFundsError(
                f"Недостаточно средств: на счёте {self._balance}, запрошено {value}."
            )
        self._balance -= value
        return self._balance

    def __str__(self) -> str:
        return f"Счёт {self.owner}: {self._balance:.2f}"

    def __repr__(self) -> str:
        return f"BankAccount(owner={self.owner!r}, balance={str(self._balance)!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BankAccount):
            return NotImplemented
        return self.owner == other.owner and self._balance == other._balance


class SavingsAccount(BankAccount):
    """Сберегательный счёт с начислением процентов."""

    def accrue_interest(self, annual_rate: Decimal | int | str) -> Decimal:
        if isinstance(annual_rate, bool):
            raise InvalidAmountError("Ставка должна быть числом.")
        try:
            rate = Decimal(str(annual_rate))
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise InvalidAmountError(f"Некорректная ставка: {annual_rate!r}.") from exc
        if not rate.is_finite() or not Decimal("0") <= rate <= Decimal("1"):
            raise InvalidAmountError("Ставка должна быть от 0 до 1 включительно.")
        interest = (self._balance * rate).quantize(KOPECK, rounding=ROUND_HALF_UP)
        return self.deposit(interest)


def main() -> None:
    account = BankAccount("Анна", "100.00")
    print(account)
    print(repr(account))
    account.deposit("50.50")
    account.withdraw("20")

    try:
        account.withdraw("1000")
    except InsufficientFundsError as exc:
        print(f"Операция отклонена: {exc}")

    savings = SavingsAccount("Иван", 200)
    savings.accrue_interest("0.05")
    print(savings)
    print(f"Счета равны: {account == BankAccount('Анна', '130.50')}")


if __name__ == "__main__":
    main()
