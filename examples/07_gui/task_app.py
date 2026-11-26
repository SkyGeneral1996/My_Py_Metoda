"""Небольшой менеджер задач: Tkinter + SQLite в памяти.

Запускайте на компьютере с графическим дисплеем:
    python examples/07_gui/task_app.py

База создаётся как :memory:, поэтому при закрытии окна задачи исчезают.
Долгая имитация выполняется в отдельном потоке, но SQLite и Tkinter
остаются только в главном потоке.
"""

from __future__ import annotations

import sqlite3
import time
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
import tkinter as tk
from tkinter import messagebox, ttk


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    done: bool


class TaskModel:
    """Модель: вся работа с SQLite сосредоточена здесь."""

    def __init__(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(
            """
            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 120),
                done INTEGER NOT NULL DEFAULT 0 CHECK(done IN (0, 1))
            );
            """
        )
        self.connection.commit()

    def list(self, search: str = "") -> list[Task]:
        pattern = f"%{search.strip()}%"
        rows = self.connection.execute(
            """
            SELECT id, title, done
            FROM tasks
            WHERE title LIKE ?
            ORDER BY done, id DESC
            """,
            (pattern,),
        ).fetchall()
        return [Task(row["id"], row["title"], bool(row["done"])) for row in rows]

    def add(self, title: str) -> int:
        title = title.strip()
        if not title:
            raise ValueError("Название задачи не может быть пустым")
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title) VALUES (?)", (title,)
            )
        return int(cursor.lastrowid)

    def rename(self, task_id: int, title: str) -> None:
        title = title.strip()
        if not title:
            raise ValueError("Название задачи не может быть пустым")
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET title = ? WHERE id = ?", (title, task_id)
            )
        if cursor.rowcount == 0:
            raise LookupError("Задача не найдена")

    def set_done(self, task_id: int, done: bool) -> None:
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET done = ? WHERE id = ?", (int(done), task_id)
            )
        if cursor.rowcount == 0:
            raise LookupError("Задача не найдена")

    def delete(self, task_id: int) -> None:
        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM tasks WHERE id = ?", (task_id,)
            )
        if cursor.rowcount == 0:
            raise LookupError("Задача не найдена")

    def close(self) -> None:
        self.connection.close()


class TaskApp:
    """Представление и обработчики команд интерфейса."""

    def __init__(self, root: tk.Tk, model: TaskModel) -> None:
        self.root = root
        self.model = model
        self.title_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Готово")
        self.report_future: Future[str] | None = None
        self.report_after_id: str | None = None
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="report")

        root.title("Задачи — Tkinter и SQLite")
        root.geometry("760x460")
        root.minsize(600, 360)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        form = ttk.LabelFrame(root, text="Действия", padding=10)
        form.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        ttk.Label(form, text="Название:").grid(row=0, column=0, sticky="w")
        self.title_entry = ttk.Entry(form, textvariable=self.title_var)
        self.title_entry.grid(row=0, column=1, columnspan=3, sticky="ew")
        self.title_entry.bind("<Return>", lambda _event: self.add_task())

        self.add_button = ttk.Button(form, text="Добавить", command=self.add_task)
        self.add_button.grid(row=1, column=0, pady=(8, 0))
        ttk.Button(form, text="Изменить", command=self.edit_task).grid(
            row=1, column=1, pady=(8, 0), sticky="w"
        )
        ttk.Button(form, text="Готово / не готово", command=self.toggle_task).grid(
            row=1, column=2, pady=(8, 0)
        )
        ttk.Button(form, text="Удалить", command=self.delete_task).grid(
            row=1, column=3, pady=(8, 0), sticky="e"
        )

        ttk.Label(form, text="Поиск:").grid(row=2, column=0, pady=(10, 0), sticky="w")
        ttk.Entry(form, textvariable=self.search_var).grid(
            row=2, column=1, sticky="ew", pady=(10, 0)
        )
        ttk.Button(form, text="Найти", command=self.refresh).grid(
            row=2, column=2, pady=(10, 0)
        )
        self.report_button = ttk.Button(
            form, text="Сформировать отчёт", command=self.start_report
        )
        self.report_button.grid(row=2, column=3, pady=(10, 0), sticky="e")

        table_frame = ttk.Frame(root, padding=(10, 0, 10, 6))
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_frame, columns=("id", "title", "done"), show="headings", selectmode="browse"
        )
        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Задача")
        self.tree.heading("done", text="Выполнена")
        self.tree.column("id", width=70, anchor="center")
        self.tree.column("title", width=520)
        self.tree.column("done", width=110, anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        ttk.Label(root, textvariable=self.status_var, padding=(10, 0, 10, 10)).grid(
            row=2, column=0, sticky="ew"
        )
        self.refresh()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def _selected_id(self) -> int | None:
        selection = self.tree.selection()
        return int(selection[0]) if selection else None

    def _validated_title(self) -> str | None:
        title = self.title_var.get().strip()
        if not title:
            messagebox.showerror("Проверка ввода", "Введите название задачи", parent=self.root)
            self.title_entry.focus_set()
            return None
        if len(title) > 120:
            messagebox.showerror(
                "Проверка ввода", "Название должно быть не длиннее 120 символов", parent=self.root
            )
            return None
        return title

    def refresh(self) -> None:
        self.tree.delete(*self.tree.get_children())
        for task in self.model.list(self.search_var.get()):
            self.tree.insert(
                "", tk.END, iid=str(task.id), values=(task.id, task.title, "Да" if task.done else "Нет")
            )

    def on_select(self, _event: tk.Event) -> None:
        selection = self.tree.selection()
        if selection:
            self.title_var.set(self.tree.item(selection[0], "values")[1])

    def add_task(self) -> None:
        title = self._validated_title()
        if title is None:
            return
        try:
            self.model.add(title)
        except sqlite3.Error as error:
            messagebox.showerror("Не удалось добавить", str(error), parent=self.root)
            return
        self.title_var.set("")
        self.search_var.set("")
        self.refresh()
        self.status_var.set("Задача добавлена")

    def edit_task(self) -> None:
        task_id = self._selected_id()
        if task_id is None:
            messagebox.showinfo("Выберите задачу", "Сначала выделите строку в таблице", parent=self.root)
            return
        title = self._validated_title()
        if title is None:
            return
        try:
            self.model.rename(task_id, title)
        except (LookupError, sqlite3.Error) as error:
            messagebox.showerror("Не удалось изменить", str(error), parent=self.root)
            return
        self.refresh()
        self.status_var.set("Задача изменена")

    def toggle_task(self) -> None:
        task_id = self._selected_id()
        if task_id is None:
            messagebox.showinfo("Выберите задачу", "Сначала выделите строку в таблице", parent=self.root)
            return
        try:
            done = self.tree.item(str(task_id), "values")[2] != "Да"
            self.model.set_done(task_id, done)
        except (LookupError, sqlite3.Error) as error:
            messagebox.showerror("Не удалось обновить", str(error), parent=self.root)
            return
        self.refresh()
        self.status_var.set("Статус изменён")

    def delete_task(self) -> None:
        task_id = self._selected_id()
        if task_id is None:
            messagebox.showinfo("Выберите задачу", "Сначала выделите строку в таблице", parent=self.root)
            return
        if not messagebox.askyesno("Удаление", "Удалить выбранную задачу?", parent=self.root):
            return
        try:
            self.model.delete(task_id)
        except (LookupError, sqlite3.Error) as error:
            messagebox.showerror("Не удалось удалить", str(error), parent=self.root)
            return
        self.title_var.set("")
        self.refresh()
        self.status_var.set("Задача удалена")

    @staticmethod
    def slow_report(summary: str) -> str:
        """Имитация долгой работы. Здесь нельзя обращаться к Tkinter."""
        time.sleep(0.5)
        return f"Отчёт готов: {summary}"

    def start_report(self) -> None:
        if self.report_future is not None and not self.report_future.done():
            return
        tasks = self.model.list()
        summary = f"всего {len(tasks)}, выполнено {sum(task.done for task in tasks)}"
        self.report_button.configure(state=tk.DISABLED)
        self.status_var.set("Отчёт готовится; окно остаётся отзывчивым…")
        self.report_future = self.executor.submit(self.slow_report, summary)
        self.report_after_id = self.root.after(50, self.poll_report)

    def poll_report(self) -> None:
        self.report_after_id = None
        future = self.report_future
        if future is None:
            return
        if not future.done():
            self.report_after_id = self.root.after(50, self.poll_report)
            return
        try:
            message = future.result()
        except Exception as error:  # Ошибку рабочего потока показываем в главном потоке.
            message = f"Не удалось подготовить отчёт: {error}"
        self.status_var.set(message)
        self.report_button.configure(state=tk.NORMAL)

    def close(self) -> None:
        if self.report_after_id is not None:
            self.root.after_cancel(self.report_after_id)
        if self.report_future is not None:
            self.report_future.cancel()
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.model.close()
        self.root.destroy()


def main() -> None:
    model = TaskModel()
    root = tk.Tk()
    TaskApp(root, model)
    root.mainloop()


if __name__ == "__main__":
    main()
