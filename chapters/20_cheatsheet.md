# Глава 20. Шпаргалка и словарь

Эта глава предназначена для повторения, а не для замены объяснений. Если конструкция незнакома, вернитесь к соответствующей главе.

## 1. Команды

```bash
# Версия Python и pip
python --version
python -m pip --version

# Виртуальное окружение
python -m venv .venv
source .venv/Scripts/activate          # Git Bash
.\.venv\Scripts\Activate.ps1          # PowerShell

# Зависимости
python -m pip install -r requirements-core.txt
python -m pip install -r requirements-ai.txt

# Проверки
python -m compileall -q examples solutions
python -m pytest -q

# Запуск примера из корня проекта
python examples/01_basics/hello.py

# Запуск и сборка устанавливаемого примера
cd examples/09_packaging_mobile
python -m packaged_demo
python -m pip install build
python -m build
cd ../..
```

## 2. Базовый синтаксис

```python
name: str = "Анна"
age: int = 20
height: float = 1.68
is_active: bool = True
nothing = None

print(f"{name}, {age} лет")
```

| Тип | Назначение | Пример |
|---|---|---|
| `int` | Целое число | `42` |
| `float` | Число с плавающей точкой | `3.14` |
| `bool` | Логическое значение | `True`, `False` |
| `str` | Текст | `"Python"` |
| `None` | Отсутствие значения | `None` |
| `list` | Изменяемая последовательность | `[1, 2, 3]` |
| `tuple` | Неизменяемая последовательность | `(1, 2)` |
| `dict` | Пары ключ–значение | `{"x": 1}` |
| `set` | Уникальные элементы | `{1, 2}` |

Аннотации типа не проверяются во время выполнения. Для статической проверки используют `mypy`, а реальные границы ввода проверяют отдельно.

## 3. Условия и циклы

```python
if score >= 90:
    grade = 5
elif score >= 75:
    grade = 4
else:
    grade = 3

for index, value in enumerate(values, start=1):
    print(index, value)

while attempts > 0:
    attempts -= 1

for item in items:
    if item is None:
        continue
    if item < 0:
        break
else:
    print("Цикл завершился без break")
```

`else` у цикла выполняется, если цикл завершился нормально, без `break`.

## 4. Коллекции и строки

```python
numbers = [1, 2, 3]
numbers.append(4)
squares = [x * x for x in numbers if x % 2 == 0]

person = {"name": "Анна", "age": 20}
person.get("city", "Не указан")

unique = set(numbers)

text = "  Python и данные  "
clean = text.strip().casefold()
words = clean.split()
joined = "-".join(words)
```

- Индекс списка начинается с `0`.
- Последний элемент: `items[-1]`.
- Срез не включает правую границу: `items[1:4]`.
- `dict.get` удобен, когда отсутствие ключа допустимо.
- `set` не хранит порядок и не содержит повторяющихся элементов.
- `tuple` может содержать изменяемые объекты, поэтому «неизменяемый» относится к структуре кортежа, а не ко всему вложенному содержимому.

## 5. Функции

```python
def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Деление на ноль")
    return a / b


def summarize(*values: float, precision: int = 2) -> dict[str, float]:
    if not values:
        raise ValueError("Нет значений")
    return {
        "sum": round(sum(values), precision),
        "mean": round(sum(values) / len(values), precision),
    }
```

- `*args` собирает позиционные аргументы в кортеж.
- `**kwargs` собирает именованные аргументы в словарь.
- Параметр после `*` можно передавать только по имени.
- Изменяемый объект не следует использовать как значение параметра по умолчанию.
- Генератор вычисляет значения по мере перебора и обычно экономит память.

## 6. ООП

```python
from dataclasses import dataclass


@dataclass
class Account:
    owner: str
    balance_minor: int = 0

    def deposit(self, amount_minor: int) -> None:
        if amount_minor <= 0:
            raise ValueError("Сумма должна быть положительной")
        self.balance_minor += amount_minor
```

- `self` — текущий экземпляр.
- `__init__` вызывается после создания объекта.
- `@property` превращает метод в атрибут чтения.
- Наследование означает «является».
- Композиция означает «содержит» и часто предпочтительнее.
- `@dataclass` уменьшает шаблонный код хранения данных.
- Метод `__str__` предназначен для человека, `__repr` — для диагностики.

## 7. Файлы и ошибки

```python
import json
from pathlib import Path

path = Path("notes.json")
data = {"notes": ["Изучить Python"]}
path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

try:
    loaded = json.loads(path.read_text(encoding="utf-8"))
except FileNotFoundError:
    loaded = data
except json.JSONDecodeError as error:
    raise ValueError("Некорректный JSON") from error
```

- Указывайте кодировку явно.
- `with open(...)` гарантирует закрытие файла.
- `pathlib` удобнее склеивания строк путей.
- Ловите конкретные исключения, а не голый `except`.
- `finally` выполняет завершающие действия.
- `raise ... from error` сохраняет причину ошибки.

## 8. Тесты

```python
import pytest


@pytest.mark.parametrize(
    ("text", "expected"),
    [("racecar", True), ("Python", False), ("", True)],
)
def test_is_palindrome(text: str, expected: bool) -> None:
    assert is_palindrome(text) is expected
```

Структура теста:

1. **Arrange:** подготовить данные.
2. **Act:** выполнить действие.
3. **Assert:** проверить результат.

Обязательные случаи: пустой вход, граница, неверный тип, отсутствующий файл, повторный вызов, максимум, ноль, неизвестная категория.

## 9. Tkinter

```python
import tkinter as tk
from tkinter import ttk


def main() -> None:
    root = tk.Tk()
    root.title("Пример")
    name = tk.StringVar()

    ttk.Label(root, text="Имя:").grid(row=0, column=0, padx=8, pady=8)
    ttk.Entry(root, textvariable=name).grid(row=0, column=1, padx=8, pady=8)

    def show_name() -> None:
        print(f"Привет, {name.get().strip()}")

    ttk.Button(root, text="Показать", command=show_name).grid(
        row=1, column=0, columnspan=2, pady=8
    )
    root.mainloop()


if __name__ == "__main__":
    main()
```

Правила:

- `grid` хорош для форм и таблиц;
- `pack` хорош для простой линейной компоновки;
- не смешивайте их без необходимости в одном контейнере;
- `StringVar` связывает поле с Python-значением;
- долгую работу выносите из главного потока;
- результаты потока применяйте через `after`;
- GUI-тесты требуют отдельной стратегии; логику модели тестируйте без окна.

## 10. SQLite

```python
import sqlite3

connection = sqlite3.connect("contacts.db")
try:
    connection.execute(
        "CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL)"
    )
    connection.execute(
        "INSERT INTO contacts(name) VALUES (?)",
        ("Анна",),
    )
    connection.commit()
    rows = connection.execute("SELECT id, name FROM contacts").fetchall()
finally:
    connection.close()
```

- Передавайте пользовательские значения через `?`.
- Не вставляйте входные данные в SQL через f-string.
- `commit` подтверждает транзакцию.
- `rollback` отменяет незавершённые изменения.
- `foreign_keys` включаются отдельно для соединения.
- Индекс ускоряет поиск, но занимает место и замедляет запись.

## 11. HTTP и asyncio

```python
import requests

response = requests.get("https://example.com", timeout=5)
response.raise_for_status()
data = response.json()
```

```python
import asyncio


async def main() -> None:
    results = await asyncio.gather(task_one(), task_two())
    print(results)
```

- Всегда задавайте `timeout`.
- `raise_for_status()` не считает успешными `4xx` и `5xx`.
- Retry допустим для безопасных идемпотентных операций.
- Не вызывайте синхронный `requests` внутри async-функции для конкурентной работы.
- `asyncio.gather` запускает корутины конкурентно.
- Отмена задачи должна обрабатываться предсказуемо.

## 12. NumPy и pandas

```python
import numpy as np
import pandas as pd

array = np.array([1, 2, 3], dtype=np.float32)
frame = pd.DataFrame({"x": [1.0, None, 3.0], "group": ["a", "b", "a"]})

filled = frame["x"].fillna(frame["x"].median())
summary = frame.groupby("group", observed=True).size()
```

- NumPy эффективен для однородных числовых массивов.
- pandas удобен для таблиц и временных рядов.
- `None` и `NaN` — не одно и то же на уровне типов.
- Проверяйте `df.dtypes`, пропуски и дубликаты.
- `.loc` выбирает по меткам, `.iloc` — по позиции.
- Не меняйте данные по цепочке присваиваний вслепую: используйте `.loc` или `.copy()`.

## 13. scikit-learn

```python
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

pipeline = Pipeline([
    ("scale", StandardScaler()),
    ("model", LogisticRegression(max_iter=1000, random_state=42)),
])
pipeline.fit(X_train, y_train)
probability = pipeline.predict_proba(X_test)[:, 1]
```

- Сначала baseline, потом сложная модель.
- Preprocessing обучается только на train.
- `Pipeline` защищает от утечки и упрощает сохранение.
- `random_state` помогает воспроизводимости, но не гарантирует побитовое совпадение на всех платформах.
- Test не используют для выбора параметров.

## 14. Метрики

| Задача | Метрики |
|---|---|
| Классификация | accuracy, precision, recall, F1, ROC-AUC, PR-AUC |
| Дисбаланс классов | balanced accuracy, PR-AUC, precision/recall по порогу |
| Регрессия | MAE, RMSE, R² |
| Вероятности | logloss, Brier score, calibration plot |
| Сегменты | метрика отдельно по группам |

Confusion matrix:

```text
                 Предсказано 0   Предсказано 1
Истина 0              TN               FP
Истина 1              FN               TP
```

## 15. PyTorch

```python
import torch
from torch import nn

model = nn.Sequential(
    nn.Linear(4, 16),
    nn.ReLU(),
    nn.Linear(16, 1),
)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_function = nn.BCEWithLogitsLoss()

model.train()
optimizer.zero_grad(set_to_none=True)
logits = model(features)
loss = loss_function(logits, targets)
loss.backward()
optimizer.step()

model.eval()
with torch.no_grad():
    prediction = model(features)
```

Порядок шага обучения:

1. `model.train()`.
2. `optimizer.zero_grad()`.
3. forward pass.
4. loss.
5. `loss.backward()`.
6. `optimizer.step()`.

Для оценки:

1. `model.eval()`.
2. `torch.no_grad()` или `inference_mode()`.
3. forward pass без градиентов.

`CrossEntropyLoss` ожидает логиты, а не уже применённый softmax.

## 16. Отладка

| Ошибка | Что проверить |
|---|---|
| `SyntaxError` | Скобки, отступы, кавычки |
| `IndentationError` | Однородность отступов |
| `NameError` | Имя, область видимости, порядок определения |
| `TypeError` | Типы аргументов и операции |
| `ValueError` | Корректность значения при верном типе |
| `KeyError` | Наличие ключа |
| `IndexError` | Длину и границы индекса |
| `AttributeError` | Наличие атрибута и тип объекта |
| `ModuleNotFoundError` | Окружение, путь, имя пакета |
| `PermissionError` | Права и открытые файлы |
| `JSONDecodeError` | Содержимое и кодировку файла |
| `OperationalError` | SQL, путь к БД, блокировка |

Полезные инструменты:

```python
print(type(value), repr(value))
breakpoint()
```

Не оставляйте отладочные `print` и `breakpoint` в финальном коде без необходимости.

## 17. Минимальный README проекта

```markdown
# Название

Назначение и пользователь.

## Возможности

- функция 1;
- функция 2.

## Установка

Команды создания окружения и установки зависимостей.

## Запуск

Одна команда для главного сценария.

## Тесты

Команда запуска тестов.

## Структура

Краткое назначение основных модулей.

## Ограничения

Что проект не делает и какие данные не поддерживает.
```

## 18. Словарь

**API** — программный интерфейс для взаимодействия компонентов.

**Артефакт модели** — сохранённый результат обучения: веса, Pipeline или checkpoint.

**Baseline** — простой метод, устанавливающий минимальный уровень качества.

**Validation** — данные для выбора модели и гиперпараметров.

**Test** — независимые данные для финальной оценки.

**Leakage** — утечка информации, недоступной в реальный момент предсказания.

**Overfitting** — хорошая работа на train и плохая на новых данных.

**Underfitting** — модель слишком проста и плохо работает даже на train.

**Epoch** — один полный проход модели по обучающей выборке.

**Batch** — группа примеров, обрабатываемая за один шаг оптимизации.

**Inference** — применение обученной модели к новым данным.

**Feature** — входной признак объекта.

**Target** — целевая величина, которую предсказывает модель.

**Pipeline** — последовательность preprocessing и модели, обучаемая как единый объект.

**CRUD** — создание, чтение, обновление и удаление.

**Идемпотентность** — повторный одинаковый запрос не меняет результат дополнительно.

**Транзакция БД** — группа операций, применяемых атомарно.

**Метрика** — числовая мера качества по выбранному критерию.

**Документирование решений** — запись того, почему выбран конкретный подход и какие у него компромиссы.

## 19. Финальный чек-лист

- [ ] Я могу написать небольшую программу без готового шаблона.
- [ ] Я понимаю изменяемые и неизменяемые объекты.
- [ ] Я могу разделить код на функции и классы по ответственности.
- [ ] Я умею читать traceback и исправлять причину ошибки.
- [ ] Я могу сохранить и прочитать данные из файла и SQLite.
- [ ] Я могу создать простое GUI и не блокировать его поток.
- [ ] Я умею писать тесты на граничные случаи.
- [ ] Я могу подготовить датасет и проверить утечку.
- [ ] Я могу обучить baseline и модель в sklearn.
- [ ] Я понимаю разницу между train, validation и test.
- [ ] Я могу объяснить метрики под конкретную задачу.
- [ ] Я могу обучить маленькую нейросеть в PyTorch.
- [ ] Я могу сохранить модель и запустить inference.
- [ ] У меня есть завершённый итоговый проект и README.
