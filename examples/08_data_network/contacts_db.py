"""CRUD, ограничения и миграции SQLite на временной базе.

Запуск:
    python examples/08_data_network/contacts_db.py

Файл БД создаётся во временном каталоге и удаляется автоматически.
"""

from __future__ import annotations

import sqlite3
import tempfile
from pathlib import Path


SCHEMA_V1 = """
CREATE TABLE contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    phone TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def connect(path: str | Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


LATEST_VERSION = 2


def _apply_migration(
    connection: sqlite3.Connection,
    statement: str,
    target_version: int,
) -> None:
    if connection.in_transaction:
        raise RuntimeError("Миграция требует соединения без активной транзакции")
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(statement)
        connection.execute(f"PRAGMA user_version = {target_version}")
        connection.commit()
    except Exception:
        connection.rollback()
        raise


def migrate(connection: sqlite3.Connection) -> None:
    """Приводит новую или старую базу к версии 2."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version > LATEST_VERSION:
        raise RuntimeError("База создана более новой версией приложения")
    if version < 1:
        _apply_migration(connection, SCHEMA_V1, 1)
        version = 1
    if version < 2:
        _apply_migration(connection, "ALTER TABLE contacts ADD COLUMN notes TEXT", 2)


def add_contact(
    connection: sqlite3.Connection,
    name: str,
    email: str,
    *,
    phone: str | None = None,
    notes: str | None = None,
) -> int:
    name = name.strip()
    email = email.strip()
    if not name or not email:
        raise ValueError("Имя и email обязательны")
    with connection:
        cursor = connection.execute(
            """
            INSERT INTO contacts(name, email, phone, notes)
            VALUES (?, ?, ?, ?)
            """,
            (name, email, phone, notes),
        )
    return int(cursor.lastrowid)


def list_contacts(connection: sqlite3.Connection, search: str = "") -> list[sqlite3.Row]:
    pattern = f"%{search.strip()}%"
    return connection.execute(
        """
        SELECT id, name, email, phone, notes
        FROM contacts
        WHERE name LIKE ? OR email LIKE ?
        ORDER BY name COLLATE NOCASE
        """,
        (pattern, pattern),
    ).fetchall()


def update_contact(
    connection: sqlite3.Connection,
    contact_id: int,
    *,
    name: str,
    email: str,
    notes: str | None,
) -> None:
    if not name.strip() or not email.strip():
        raise ValueError("Имя и email обязательны")
    with connection:
        cursor = connection.execute(
            """
            UPDATE contacts
            SET name = ?, email = ?, notes = ?
            WHERE id = ?
            """,
            (name.strip(), email.strip(), notes, contact_id),
        )
    if cursor.rowcount == 0:
        raise LookupError("Контакт не найден")


def delete_contact(connection: sqlite3.Connection, contact_id: int) -> None:
    with connection:
        cursor = connection.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
    if cursor.rowcount == 0:
        raise LookupError("Контакт не найден")


def print_contacts(connection: sqlite3.Connection, search: str = "") -> None:
    rows = list_contacts(connection, search)
    if not rows:
        print("  ничего не найдено")
        return
    for row in rows:
        # None означает отсутствие заметки; это не пустая строка.
        notes = "нет заметки" if row["notes"] is None else row["notes"]
        print(f'  #{row["id"]}: {row["name"]}, {row["email"]}, заметка: {notes}')


def demonstrate_rollback(connection: sqlite3.Connection) -> None:
    before = connection.execute("SELECT count(*) FROM contacts").fetchone()[0]
    try:
        with connection:
            connection.execute(
                "INSERT INTO contacts(name, email) VALUES (?, ?)",
                ("Временный", "temporary@example.test"),
            )
            raise RuntimeError("Имитируем сбой после вставки")
    except RuntimeError as error:
        print(f"Транзакция отменена: {error}")
    after = connection.execute("SELECT count(*) FROM contacts").fetchone()[0]
    assert before == after, "Откат не удался"


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="metoda_contacts_") as directory:
        database = Path(directory) / "contacts.db"
        connection = connect(database)
        try:
            migrate(connection)
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            print(f"Версия схемы: {version}")

            first = add_contact(
                connection, "Анна", "anna@example.test", phone="+7 000 000-00-01"
            )
            second = add_contact(
                connection,
                "Борис",
                "boris@example.test",
                notes="Позвонить в понедельник",
            )
            print("Контакты после добавления:")
            print_contacts(connection)

            try:
                add_contact(connection, "Другая Анна", "ANNA@example.test")
            except sqlite3.IntegrityError as error:
                print(f"Дубликат email отклонён ограничением: {error}")

            print("Поиск по слову 'Анна':")
            print_contacts(connection, "Анна")

            update_contact(
                connection,
                first,
                name="Анна Смирнова",
                email="anna.smirnova@example.test",
                notes="Контакт из учебного примера",
            )
            demonstrate_rollback(connection)

            delete_contact(connection, second)
            print("Итоговый список:")
            print_contacts(connection)

            # Ранее добавленная колонка notes показывает результат миграции v1 -> v2.
            columns = [row["name"] for row in connection.execute("PRAGMA table_info(contacts)")]
            print(f"Колонки схемы: {', '.join(columns)}")
            assert "notes" in columns
        finally:
            connection.close()
            print("Соединение с SQLite закрыто")
    print("Временная база удалена")


if __name__ == "__main__":
    main()
