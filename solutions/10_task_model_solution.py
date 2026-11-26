"""Решение упражнения 10B: модель задач без графического интерфейса."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    done: bool


class TaskModel:
    def __init__(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.connection.execute(
            """
            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0, 1))
            )
            """
        )
        self.connection.commit()

    @staticmethod
    def validate_title(title: str) -> str:
        title = title.strip()
        if not title:
            raise ValueError("Название не может быть пустым")
        return title

    def add(self, title: str) -> int:
        title = self.validate_title(title)
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title) VALUES (?)", (title,)
            )
        return int(cursor.lastrowid)

    def all(self) -> list[Task]:
        rows = self.connection.execute(
            "SELECT id, title, done FROM tasks ORDER BY id"
        ).fetchall()
        return [Task(task_id, title, bool(done)) for task_id, title, done in rows]

    def set_done(self, task_id: int, done: bool) -> None:
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET done = ? WHERE id = ?", (int(done), task_id)
            )
        if cursor.rowcount == 0:
            raise LookupError("Задача не найдена")

    def delete(self, task_id: int) -> None:
        with self.connection:
            cursor = self.connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        if cursor.rowcount == 0:
            raise LookupError("Задача не найдена")

    def close(self) -> None:
        self.connection.close()


if __name__ == "__main__":
    model = TaskModel()
    try:
        first = model.add("Изучить Tkinter")
        model.add("Разобраться с grid")
        model.set_done(first, True)
        for task in model.all():
            print(task)
    finally:
        model.close()
