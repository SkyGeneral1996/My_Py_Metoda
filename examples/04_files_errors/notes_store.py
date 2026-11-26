"""Хранилище заметок в JSON с проверкой данных и атомарной заменой файла."""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path

Note = dict[str, object]


class NotesStoreError(Exception):
    """Общая ошибка хранилища заметок."""


class NoteValidationError(NotesStoreError, ValueError):
    """В заметке или в содержимом файла обнаружены неверные данные."""


def _validate_note(raw: object, position: int) -> Note:
    if not isinstance(raw, dict):
        raise NoteValidationError(f"Заметка №{position + 1} должна быть объектом.")

    note_id = raw.get("id")
    title = raw.get("title")
    body = raw.get("body", "")
    tags = raw.get("tags", [])

    if isinstance(note_id, bool) or not isinstance(note_id, int) or note_id < 1:
        raise NoteValidationError(f"У заметки №{position + 1} неверный id.")
    if not isinstance(title, str) or not title.strip():
        raise NoteValidationError(f"У заметки №{position + 1} нет заголовка.")
    if not isinstance(body, str):
        raise NoteValidationError(f"У заметки №{position + 1} неверный текст.")
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        raise NoteValidationError(f"У заметки №{position + 1} неверные теги.")

    return {"id": note_id, "title": title, "body": body, "tags": tags.copy()}


def _validate_notes(raw: object) -> list[Note]:
    if not isinstance(raw, list):
        raise NoteValidationError("Файл должен содержать JSON-массив заметок.")
    notes = [_validate_note(item, position) for position, item in enumerate(raw)]
    ids = [note["id"] for note in notes]
    if len(ids) != len(set(ids)):
        raise NoteValidationError("В файле есть повторяющиеся id заметок.")
    return notes


def _copy_note(note: Note) -> Note:
    copied = note.copy()
    copied["tags"] = list(note["tags"])  # type: ignore[arg-type]
    return copied


def _atomic_write_text(path: Path, text: str) -> None:
    """Сначала записать временный файл, затем заменить целевой файл."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
        )
    except OSError as exc:
        raise NotesStoreError(f"Не удалось создать временный файл: {path}") from exc

    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, path)
    except BaseException:
        # Временный файл нужно убрать и при ошибке, и при прерывании программы.
        try:
            temporary_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


class NotesStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> list[Note]:
        try:
            content = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return []
        except (OSError, UnicodeError) as exc:
            raise NotesStoreError(f"Не удалось прочитать файл: {self.path}") from exc

        try:
            raw = json.loads(content)
        except json.JSONDecodeError as exc:
            raise NoteValidationError(f"Файл не содержит корректный JSON: {self.path}") from exc
        return _validate_notes(raw)

    def save(self, notes: Iterable[Note]) -> None:
        validated = _validate_notes(list(notes))
        text = json.dumps(validated, ensure_ascii=False, indent=2) + "\n"
        try:
            _atomic_write_text(self.path, text)
        except OSError as exc:
            raise NotesStoreError(f"Не удалось сохранить файл: {self.path}") from exc

    def add(
        self,
        notes: list[Note],
        title: str,
        body: str = "",
        tags: Iterable[str] = (),
    ) -> Note:
        if not isinstance(title, str) or not title.strip():
            raise NoteValidationError("Заголовок не может быть пустым.")
        if len(title.strip()) > 120:
            raise NoteValidationError("Заголовок не должен быть длиннее 120 символов.")
        if not isinstance(body, str):
            raise NoteValidationError("Текст заметки должен быть строкой.")
        if isinstance(tags, str):
            raise NoteValidationError("Теги нужно передавать коллекцией, а не строкой.")

        clean_tags: list[str] = []
        for tag in tags:
            if not isinstance(tag, str):
                raise NoteValidationError("Каждый тег должен быть строкой.")
            clean_tag = tag.strip().casefold()
            if clean_tag and clean_tag not in clean_tags:
                clean_tags.append(clean_tag)

        next_id = max((int(note["id"]) for note in notes), default=0) + 1
        note: Note = {
            "id": next_id,
            "title": title.strip(),
            "body": body,
            "tags": clean_tags,
        }
        notes.append(note)
        return note

    def find(self, notes: Iterable[Note], query: str) -> list[Note]:
        if not isinstance(query, str):
            raise NoteValidationError("Поисковый запрос должен быть строкой.")
        normalized_query = query.strip().casefold()
        if not normalized_query:
            return []
        found: list[Note] = []
        for note in notes:
            haystack = f"{note['title']} {note['body']} {' '.join(note['tags'])}"  # type: ignore[arg-type]
            if normalized_query in haystack.casefold():
                found.append(_copy_note(note))
        return found


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="notes-store-") as directory:
        store = NotesStore(Path(directory) / "notes.json")
        notes = store.load()
        store.add(notes, "Список дел", "Выучить pathlib", ["Python", "учеба"])
        store.add(notes, "Идеи", "Добавить поиск по тегам", ["идеи"])
        store.save(notes)

        restored = store.load()
        print(f"Сохранено заметок: {len(restored)}")
        print(f"Найдено по слову 'python': {len(store.find(restored, 'python'))}")
        for note in restored:
            print(f"{note['id']}. {note['title']}: {note['body']}")


if __name__ == "__main__":
    main()
