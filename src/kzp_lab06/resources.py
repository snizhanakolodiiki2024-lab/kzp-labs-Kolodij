"""Контекстні менеджери для керування ресурсами."""

from pathlib import Path
from types import TracebackType
from typing import TextIO


class CsvSource:
    """Контекстний менеджер для безпечного читання CSV-файлів."""

    def __init__(self, path: Path) -> None:
        """Зберігає шлях до CSV-файла."""
        self._path = path
        self._source: TextIO | None = None

    def __enter__(self) -> TextIO:
        """Відкриває CSV-файл у режимі читання."""
        if self._source is not None:
            raise RuntimeError("CSV-файл уже відкрито")

        self._source = self._path.open(
            "r",
            encoding="utf-8",
            newline="",
        )

        return self._source

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        """Гарантовано закриває файл та не приховує винятки."""
        try:
            if self._source is not None:
                self._source.close()
        finally:
            self._source = None

        return False
