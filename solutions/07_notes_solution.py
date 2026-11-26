"""Решение мини-проекта: автономный блокнот с сохранением заметок в JSON."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path


class Note:
    def __init__(self, note_id: int, title: str, text: str) -> None:
        if isinstance(note_id, bool) or not isinstance(note_id, int) or note_id < 1:
            raise ValueError("Некорректный номер заметки.")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Заголовок не может быть пустым.")
        if not isinstance(text, str):
            raise ValueError("Текст заметки должен быть строкой.")
        self.note_id = note_id
        self.title = title.strip()
        self.text = text

    def to_dict(self) -> dict[str, str | int]:
        return {"id": self.note_id, "title": self.title, "text": self.text}


class Notebook:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.notes: list[Note] = []

    def load(self) -> None:
        if not self.path.exists():
            self.notes = []
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Не удалось загрузить блокнот: {self.path}") from exc
        if not isinstance(raw, list):
            raise ValueError("В файле блокнота должен быть список.")
        self.notes = []
        for item in raw:
            if not isinstance(item, dict):
                raise ValueError("Каждая заметка в файле должна быть объектом.")
            try:
                note = Note(item["id"], item["title"], item["text"])
            except KeyError as exc:
                raise ValueError("В заметке отсутствует обязательное поле.") from exc
            if any(existing.note_id == note.note_id for existing in self.notes):
                raise ValueError("В файле есть повторяющиеся номера заметок.")
            self.notes.append(note)

    def add(self, title: str, text: str = "") -> Note:
        next_id = max((note.note_id for note in self.notes), default=0) + 1
        note = Note(next_id, title, text)
        self.notes.append(note)
        return note

    def delete(self, note_id: int) -> None:
        for index, note in enumerate(self.notes):
            if note.note_id == note_id:
                del self.notes[index]
                return
        raise ValueError(f"Заметка {note_id} не найдена.")

    def search(self, query: str) -> list[Note]:
        normalized = query.strip().casefold()
        if not normalized:
            return []
        return [
            note
            for note in self.notes
            if normalized in f"{note.title} {note.text}".casefold()
        ]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            [note.to_dict() for note in self.notes], ensure_ascii=False, indent=2
        ) + "\n"
        descriptor, name = tempfile.mkstemp(
            prefix=f".{self.path.name}.", suffix=".tmp", dir=self.path.parent
        )
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        except BaseException:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
            raise


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="notebook-solution-") as directory:
        path = Path(directory) / "notebook.json"
        notebook = Notebook(path)
        notebook.load()
        notebook.add("План на день", "Разобрать файлы и исключения")
        notebook.add("Идея", "Добавить экспорт в CSV")
        notebook.save()

        restored = Notebook(path)
        restored.load()
        print(f"Заметок после перезагрузки: {len(restored.notes)}")
        print(f"Найдено: {[note.title for note in restored.search('экспорт')]}")


if __name__ == "__main__":
    main()
