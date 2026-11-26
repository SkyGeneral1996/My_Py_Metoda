"""Демонстрация pack, grid, StringVar, команд и валидации Tkinter.

Требуется графический дисплей:
    python examples/07_gui/layout_demo.py
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk


class LayoutDemo:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.name_var = tk.StringVar(value="")
        self.age_var = tk.StringVar(value="")
        self.greeting_var = tk.StringVar(value="Введите имя и возраст")
        self.agree_var = tk.BooleanVar(value=False)
        self.register_digits = root.register(self.validate_age)

        root.title("Раскладка Tkinter")
        root.geometry("560x380")
        root.minsize(480, 330)

        # pack удобен для крупных вертикальных областей.
        header = ttk.Frame(root, padding=12)
        header.pack(fill=tk.X)
        ttk.Label(header, text="Пример формы", font=("TkDefaultFont", 16)).pack(anchor=tk.W)
        ttk.Label(header, text="Верх и низ размещаются через pack, поля — через grid.").pack(anchor=tk.W)

        body = ttk.LabelFrame(root, text="Данные", padding=12)
        body.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(3, weight=1)

        ttk.Label(body, text="Имя:").grid(row=0, column=0, sticky=tk.W, pady=4)
        name_entry = ttk.Entry(body, textvariable=self.name_var)
        name_entry.grid(row=0, column=1, sticky=tk.EW, pady=4)

        ttk.Label(body, text="Возраст:").grid(row=1, column=0, sticky=tk.W, pady=4)
        age_entry = ttk.Entry(
            body,
            textvariable=self.age_var,
            validate="key",
            validatecommand=(self.register_digits, "%P"),
        )
        age_entry.grid(row=1, column=1, sticky=tk.EW, pady=4)

        ttk.Checkbutton(
            body, text="Я понимаю, что данные никуда не отправляются", variable=self.agree_var
        ).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=8)

        output = ttk.Label(body, textvariable=self.greeting_var, wraplength=430)
        output.grid(row=3, column=0, columnspan=2, sticky=tk.NW, pady=8)

        buttons = ttk.Frame(body)
        buttons.grid(row=4, column=0, columnspan=2, sticky=tk.E, pady=(4, 0))
        ttk.Button(buttons, text="Очистить", command=self.clear).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(buttons, text="Показать", command=self.submit).pack(side=tk.LEFT)

        footer = ttk.Frame(root, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Label(footer, text="Команды кнопок — методы без аргументов; возврат Entry запускает submit.").pack(
            anchor=tk.W
        )
        name_entry.focus_set()
        root.bind("<Return>", lambda _event: self.submit())
        root.bind("<Escape>", lambda _event: root.destroy())

    def validate_age(self, proposed: str) -> bool:
        # %P — значение поля после предлагаемого изменения.
        return (proposed.isascii() and proposed.isdigit()) or proposed == ""

    def clear(self) -> None:
        self.name_var.set("")
        self.age_var.set("")
        self.agree_var.set(False)
        self.greeting_var.set("Введите имя и возраст")

    def submit(self) -> None:
        name = self.name_var.get().strip()
        age_text = self.age_var.get().strip()
        if not name or not age_text:
            messagebox.showwarning("Неполные данные", "Заполните имя и возраст", parent=self.root)
            return
        age = int(age_text)
        if not 1 <= age <= 120:
            messagebox.showwarning("Проверка", "Возраст должен быть от 1 до 120", parent=self.root)
            return
        if not self.agree_var.get():
            messagebox.showinfo("Подтверждение", "Отметьте пункт согласия", parent=self.root)
            return
        self.greeting_var.set(f"Здравствуйте, {name}! Возраст: {age}.")
        messagebox.showinfo(
            "Форма проверена", "Данные корректны и остались только в этом окне", parent=self.root
        )


def main() -> None:
    root = tk.Tk()
    LayoutDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
