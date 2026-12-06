"""Порівняння словникового та об'єктного аналізу CSV."""

from collections.abc import Iterable
from contextlib import closing
from itertools import islice
from pathlib import Path

from .analysis import (
    DEFAULT_THRESHOLD,
    max_reading,
    sum_by_meter,
    summarize,
    total_cost,
    unique_meters,
)
from .loader import iter_readings, load_readings, load_records
from .models import Reading


def analyze_dictionary_in_memory(
    path: Path,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, object]:
    """Аналізує CSV за допомогою словникової моделі Lab 6."""
    records = load_records(path)
    totals = sum_by_meter(records)

    return {
        "count": len(records),
        "total_value": sum(totals.values()),
        "total_cost": total_cost(records),
        "maximum": max_reading(records),
        "totals": totals,
        "meters": sorted(unique_meters(records)),
        "filtered": summarize(
            records,
            "value",
            "cost",
            threshold=threshold,
        ),
    }


def _analyze_objects(
    readings: Iterable[Reading],
    threshold: float,
) -> dict[str, object]:
    """Виконує спільний поліморфний аналіз об'єктів."""
    count = 0
    cost = 0.0
    totals: dict[str, float] = {}
    maximum: Reading | None = None

    filtered_count = 0
    filtered_value = 0.0
    filtered_cost = 0.0

    for reading in readings:
        meter = reading.meter
        value = reading.value
        reading_cost = reading.cost()

        count += 1
        cost += reading_cost

        totals[meter] = totals.get(meter, 0.0) + value

        if maximum is None or value > maximum.value:
            maximum = reading

        if value > threshold:
            filtered_count += 1
            filtered_value += value
            filtered_cost += reading_cost

    totals = dict(sorted(totals.items()))

    maximum_data = None

    if maximum is not None:
        maximum_data = {
            "meter": maximum.meter,
            "date": maximum.date,
            "value": maximum.value,
            "tariff": maximum.tariff,
        }

    return {
        "count": count,
        "total_value": sum(totals.values()),
        "total_cost": cost,
        "maximum": maximum_data,
        "totals": totals,
        "meters": sorted(totals),
        "filtered": {
            "count": filtered_count,
            "value": filtered_value,
            "cost": filtered_cost,
        },
    }


def analyze_in_memory(
    path: Path,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, object]:
    """Аналізує CSV із завантаженням усіх об'єктів у пам'ять."""
    readings = load_readings(path)

    return _analyze_objects(readings, threshold)


def analyze_streaming(
    path: Path,
    threshold: float = DEFAULT_THRESHOLD,
    batch_size: int = 1024,
) -> dict[str, object]:
    """Потоково аналізує об'єкти обмеженими порціями."""
    if batch_size <= 0:
        raise ValueError("Розмір порції має бути додатним")

    def iter_batches() -> Iterable[Reading]:
        """Повертає об'єкти з послідовних порцій CSV."""
        with closing(iter_readings(path)) as readings:
            while batch := list(islice(readings, batch_size)):
                yield from batch

    with closing(iter_batches()) as readings:
        return _analyze_objects(readings, threshold)
