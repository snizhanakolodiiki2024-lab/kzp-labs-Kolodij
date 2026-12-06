"""Аналіз комунальних показників засобами Python."""

from collections.abc import Iterable, Sequence

from kzp_lab06.models import (
    DetailedReadingProtocol,
    ReadingProtocol,
    ReadingSummary,
)

DEFAULT_THRESHOLD = 75.0


def filter_above_threshold(
    records: list[dict[str, object]],
    threshold: float = DEFAULT_THRESHOLD,
) -> list[dict[str, object]]:
    """Повертає записи зі споживанням понад заданий поріг."""
    return [record for record in records if float(record["value"]) > threshold]


def sum_by_meter(
    records: list[dict[str, object]],
) -> dict[str, float]:
    """Обчислює сумарне споживання за кожним лічильником."""
    totals: dict[str, float] = {}

    for record in records:
        meter = str(record["meter"])
        value = float(record["value"])
        totals[meter] = totals.get(meter, 0.0) + value

    return dict(sorted(totals.items()))


def unique_meters(
    records: list[dict[str, object]],
) -> set[str]:
    """Повертає множину унікальних лічильників."""
    return {str(record["meter"]) for record in records}


def total_cost(
    records: list[dict[str, object]],
) -> float:
    """Обчислює загальну вартість споживання."""
    return sum(
        (float(record["value"]) * float(record["tariff"]) for record in records),
        0.0,
    )


def max_reading(
    records: list[dict[str, object]],
) -> dict[str, object] | None:
    """Повертає запис із найбільшим значенням споживання."""
    return max(
        records,
        key=lambda record: float(record["value"]),
        default=None,
    )


def summarize(
    records: list[dict[str, object]],
    *metrics: str,
    threshold: float = DEFAULT_THRESHOLD,
    **labels: str,
) -> dict[str, object]:
    """Обчислює вибрані показники після відбору записів."""
    allowed_metrics = {"value", "cost"}

    for metric in metrics:
        if metric not in allowed_metrics:
            raise ValueError(f"Невідома метрика: {metric}")

    selected = filter_above_threshold(records, threshold)

    result: dict[str, object] = {"count": len(selected)}

    for metric in metrics:
        label = labels.get(metric, metric)

        if label in result:
            raise ValueError(f"Повторювана назва показника: {label}")

        if metric == "value":
            result[label] = sum(
                (float(record["value"]) for record in selected),
                0.0,
            )
        elif metric == "cost":
            result[label] = total_cost(selected)

    return result


def summarize_readings(
    readings: Iterable[ReadingProtocol],
) -> ReadingSummary:
    """Обчислює загальні витрати та витрати за лічильниками."""
    count = 0
    total = 0.0
    costs: dict[str, float] = {}

    for reading in readings:
        cost = reading.cost()

        count += 1
        total += cost
        costs[reading.meter] = costs.get(reading.meter, 0.0) + cost

    return ReadingSummary(
        count=count,
        total_cost=total,
        cost_by_meter=tuple(sorted(costs.items())),
    )


def filter_readings_above_threshold(
    readings: Sequence[DetailedReadingProtocol],
    threshold: float = DEFAULT_THRESHOLD,
) -> list[DetailedReadingProtocol]:
    """Повертає об'єкти зі споживанням понад заданий поріг."""
    return [reading for reading in readings if reading.value > threshold]


def sum_readings_by_meter(
    readings: Sequence[DetailedReadingProtocol],
) -> dict[str, float]:
    """Обчислює сумарне споживання за лічильниками."""
    totals: dict[str, float] = {}

    for reading in readings:
        totals[reading.meter] = totals.get(reading.meter, 0.0) + reading.value

    return dict(sorted(totals.items()))


def unique_reading_meters(
    readings: Sequence[DetailedReadingProtocol],
) -> set[str]:
    """Повертає множину унікальних лічильників."""
    return {reading.meter for reading in readings}


def total_reading_cost(
    readings: Iterable[ReadingProtocol],
) -> float:
    """Поліморфно обчислює загальну вартість споживання."""
    return sum((reading.cost() for reading in readings), 0.0)


def max_object_reading(
    readings: Sequence[DetailedReadingProtocol],
) -> DetailedReadingProtocol | None:
    """Повертає об'єкт із найбільшим споживанням."""
    return max(
        readings,
        key=lambda reading: reading.value,
        default=None,
    )


def summarize_object_metrics(
    readings: Sequence[DetailedReadingProtocol],
    *metrics: str,
    threshold: float = DEFAULT_THRESHOLD,
    **labels: str,
) -> dict[str, object]:
    """Обчислює вибрані метрики об'єктних записів."""
    allowed_metrics = {"value", "cost"}

    for metric in metrics:
        if metric not in allowed_metrics:
            raise ValueError(f"Невідома метрика: {metric}")

    selected = filter_readings_above_threshold(readings, threshold)

    result: dict[str, object] = {"count": len(selected)}

    for metric in metrics:
        label = labels.get(metric, metric)

        if label in result:
            raise ValueError(f"Повторювана назва показника: {label}")

        if metric == "value":
            result[label] = sum(
                (reading.value for reading in selected),
                0.0,
            )
        elif metric == "cost":
            result[label] = total_reading_cost(selected)

    return result
