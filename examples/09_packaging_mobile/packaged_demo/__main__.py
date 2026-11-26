"""Точка входа для python -m packaged_demo и console script."""

from __future__ import annotations

import argparse

from . import __version__
from .core import format_summary


def positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("нужно положительное число")
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Демонстрация установленного Python-пакета")
    parser.add_argument("--name", default="мир", help="Имя для приветствия")
    parser.add_argument(
        "--numbers", nargs="*", type=positive_int, default=[3, 1, 4], help="Целые числа"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    try:
        summary = format_summary(args.name, args.numbers)
    except ValueError as error:
        parser.error(str(error))
    print(f"Здравствуйте, {args.name.strip()}!")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
