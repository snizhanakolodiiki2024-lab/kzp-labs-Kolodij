"""Завантаження та валідація комунальних показників із CSV."""

import csv
import math
from collections.abc import Generator
from contextlib import closing
from datetime import date
from pathlib import Path

from .errors import DataError
from .models import ElectricityReading, Reading, WaterReading
from .resources import CsvSource

REQUIRED_FIELDS = {"meter", "date", "value", "tariff"}


def parse_text(
    row: dict[str, str],
    field: str,
    row_number: int,
) -> str:
    """Перевіряє та нормалізує текстове поле."""
    value = row.get(field)

    if value is None or not value.strip():
        raise DataError(f"Рядок {row_number}: поле {field} порожнє")

    return value.strip().replace("\r\n", "\n").replace("\r", "\n")


def parse_number(
    row: dict[str, str],
    field: str,
    row_number: int,
) -> float:
    """Перетворює поле на невід'ємне скінченне число."""
    text = parse_text(row, field, row_number)

    try:
        value = float(text)
    except ValueError as error:
        raise DataError(f"Рядок {row_number}: поле {field} має бути числом") from error

    if not math.isfinite(value) or value < 0:
        raise DataError(f"Рядок {row_number}: поле {field} має бути невід'ємним скінченним числом")

    return value


def parse_date(
    row: dict[str, str],
    row_number: int,
) -> date:
    """Перетворює текстову дату на об'єкт date."""
    text = parse_text(row, "date", row_number)

    try:
        result = date.fromisoformat(text)

        if result.isoformat() != text:
            raise ValueError("Очікується формат YYYY-MM-DD")

        return result

    except ValueError as error:
        raise DataError(f"Рядок {row_number}: некоректне поле date") from error


def _iter_validated_fields(
    path: Path,
) -> Generator[tuple[str, date, float, float], None, None]:
    """Потоково читає та перевіряє поля CSV."""
    try:
        with CsvSource(path) as source:
            reader = csv.DictReader(source, strict=True)

            try:
                fields = reader.fieldnames

                if (
                    fields is None
                    or len(fields) != len(REQUIRED_FIELDS)
                    or set(fields) != REQUIRED_FIELDS
                ):
                    raise DataError("Некоректний заголовок CSV")

                for row_number, row in enumerate(reader, start=2):
                    if None in row:
                        raise DataError(f"Рядок {row_number}: зайві поля")

                    yield (
                        parse_text(row, "meter", row_number),
                        parse_date(row, row_number),
                        parse_number(row, "value", row_number),
                        parse_number(row, "tariff", row_number),
                    )

            except csv.Error as error:
                raise DataError(f"Рядок {reader.line_num}: пошкоджений CSV") from error

    except (OSError, UnicodeError) as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error


def iter_records(
    path: Path,
) -> Generator[dict[str, object], None, None]:
    """Повертає словникові записи для сумісності з Lab 6."""
    with closing(_iter_validated_fields(path)) as fields:
        for meter, reading_date, value, tariff in fields:
            yield {
                "meter": meter,
                "date": reading_date,
                "value": value,
                "tariff": tariff,
            }


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає CSV та повертає список перевірених словникових записів."""
    return list(iter_records(path))


def create_reading(
    meter: str,
    reading_date: date,
    value: float,
    tariff: float,
) -> Reading:
    """Створює відповідний тип комунального показника."""
    normalized_meter = meter.strip().casefold()

    if normalized_meter.startswith("електролічильник"):
        return ElectricityReading(meter, reading_date, value, tariff)

    if normalized_meter.startswith("водомір"):
        return WaterReading(meter, reading_date, value, tariff)

    return Reading(meter, reading_date, value, tariff)


def iter_readings(
    path: Path,
) -> Generator[Reading, None, None]:
    """Потоково читає CSV та створює об'єкти показників."""
    with closing(_iter_validated_fields(path)) as fields:
        for meter, reading_date, value, tariff in fields:
            yield create_reading(meter, reading_date, value, tariff)


def load_readings(path: Path) -> list[Reading]:
    """Повертає список об'єктів комунальних показників."""
    return list(iter_readings(path))
