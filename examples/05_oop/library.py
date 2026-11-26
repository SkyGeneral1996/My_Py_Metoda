"""Библиотека: dataclass, композиция и защита правил выдачи книг."""

from __future__ import annotations

from dataclasses import dataclass, field


class LibraryError(Exception):
    """Общая ошибка библиотеки."""


class BookNotFoundError(LibraryError, LookupError):
    """Книга с таким ISBN отсутствует."""


class BookUnavailableError(LibraryError):
    """Книга уже выдана читателю."""


@dataclass(frozen=True, slots=True)
class Book:
    title: str
    author: str
    year: int
    isbn: str

    def __post_init__(self) -> None:
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Название не может быть пустым.")
        if not isinstance(self.author, str) or not self.author.strip():
            raise ValueError("Автор не может быть пустым.")
        if not isinstance(self.isbn, str):
            raise ValueError("ISBN должен быть строкой.")
        title = self.title.strip()
        author = self.author.strip()
        isbn = self.isbn.replace("-", "").replace(" ", "")
        if isinstance(self.year, bool) or not isinstance(self.year, int) or not 1 <= self.year <= 9999:
            raise ValueError("Год должен быть целым числом от 1 до 9999.")
        if len(isbn) != 13 or not isbn.isdigit():
            raise ValueError("ISBN-13 должен содержать ровно 13 цифр.")
        object.__setattr__(self, "title", title)
        object.__setattr__(self, "author", author)
        object.__setattr__(self, "isbn", isbn)


@dataclass(slots=True)
class Catalog:
    """Отдельный компонент, отвечающий только за хранение книг."""

    _books: dict[str, Book] = field(default_factory=dict, init=False, repr=False)

    def add(self, book: Book) -> None:
        if book.isbn in self._books:
            raise ValueError(f"Книга {book.isbn} уже есть в каталоге.")
        self._books[book.isbn] = book

    def get(self, isbn: str) -> Book:
        if not isinstance(isbn, str):
            raise ValueError("ISBN должен быть строкой.")
        normalized = isbn.replace("-", "").replace(" ", "")
        try:
            return self._books[normalized]
        except KeyError as exc:
            raise BookNotFoundError(f"Книга {isbn!r} не найдена.") from exc

    def all_books(self) -> list[Book]:
        return sorted(self._books.values(), key=lambda book: (book.title.casefold(), book.year))


class Library:
    def __init__(self) -> None:
        self.catalog = Catalog()
        self._loans: dict[str, str] = {}

    def add_book(self, book: Book) -> None:
        self.catalog.add(book)

    def borrow(self, isbn: str, member_id: str) -> Book:
        book = self.catalog.get(isbn)
        if not isinstance(member_id, str) or not member_id.strip():
            raise ValueError("Номер читателя не может быть пустым.")
        if book.isbn in self._loans:
            raise BookUnavailableError(f"Книга {book.title!r} уже выдана.")
        self._loans[book.isbn] = member_id.strip()
        return book

    def return_book(self, isbn: str) -> Book:
        book = self.catalog.get(isbn)
        if book.isbn not in self._loans:
            raise BookUnavailableError("Эта книга не находилась на руках.")
        del self._loans[book.isbn]
        return book

    def search(self, query: str) -> list[Book]:
        if not isinstance(query, str):
            raise ValueError("Поисковый запрос должен быть строкой.")
        normalized = query.strip().casefold()
        if not normalized:
            return []
        return [
            book
            for book in self.catalog.all_books()
            if normalized in f"{book.title} {book.author} {book.isbn}".casefold()
            and book.isbn not in self._loans
        ]

    def loaned_books(self) -> list[tuple[Book, str]]:
        return [(self.catalog.get(isbn), member) for isbn, member in self._loans.items()]


def main() -> None:
    library = Library()
    first = Book("Чистый Python", "Дэн Бейдер", 2021, "978-5-604-58828-3")
    second = Book("Автоматизация рутины", "Эл Свейгарт", 2019, "978-5-604-00447-5")
    library.add_book(first)
    library.add_book(second)

    borrowed = library.borrow(first.isbn, "R-001")
    print(f"Выдана книга: {borrowed.title}")
    try:
        library.borrow(first.isbn, "R-002")
    except BookUnavailableError as exc:
        print(f"Повторная выдача запрещена: {exc}")

    print(f"Доступно по запросу 'Python': {len(library.search('Python'))}")
    library.return_book(first.isbn)
    print(f"После возврата доступно: {len(library.search('Python'))}")


if __name__ == "__main__":
    main()
