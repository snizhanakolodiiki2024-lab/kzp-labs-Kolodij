"""Формування та запис звіту комунальних показників."""

from pathlib import Path

from .analysis import (
    DEFAULT_THRESHOLD,
    max_object_reading,
    max_reading,
    sum_by_meter,
    sum_readings_by_meter,
    summarize,
    summarize_object_metrics,
    total_cost,
    total_reading_cost,
    unique_meters,
    unique_reading_meters,
)
from .models import Reading


def display_meter(meter: str) -> str:
    """Повертає назву лічильника в одному рядку звіту."""
    return meter.replace("\\", "\\\\").replace("\n", "\\n")


def _render_report(
    *,
    count: int,
    totals: dict[str, float],
    meters: set[str],
    maximum: tuple[str, str, float] | None,
    cost: float,
    summary: dict[str, object],
    threshold: float,
) -> str:
    """Формує спільне текстове представлення результатів аналізу."""
    lines = [
        "ЗВІТ КОМУНАЛЬНИХ ПОКАЗНИКІВ",
        "Лабораторна робота №6. Варіант №9",
        "",
        f"Кількість записів: {count}",
        f"Кількість унікальних лічильників: {len(meters)}",
        f"Сумарне споживання: {sum(totals.values()):.2f}",
        f"Загальна вартість: {cost:.2f} грн",
        "",
        "НАЙБІЛЬШИЙ ПОКАЗНИК",
    ]

    if maximum is None:
        lines.append("Дані відсутні")
    else:
        meter, reading_date, value = maximum

        lines.extend(
            [
                f"Лічильник: {display_meter(meter)}",
                f"Дата: {reading_date}",
                f"Значення: {value:.2f}",
            ]
        )

    lines.extend(["", "СУМАРНЕ СПОЖИВАННЯ ЗА ЛІЧИЛЬНИКАМИ"])

    for meter, value in sorted(totals.items()):
        lines.append(f"{display_meter(meter)}: {value:.2f}")

    if not totals:
        lines.append("Дані відсутні")

    lines.extend(["", "УНІКАЛЬНІ ЛІЧИЛЬНИКИ"])

    for meter in sorted(meters):
        lines.append(display_meter(meter))

    if not meters:
        lines.append("Дані відсутні")

    lines.extend(
        [
            "",
            f"ВІДБІР ЗАПИСІВ: value > {threshold:.2f}",
            f"Кількість відібраних записів: {summary['count']}",
            f"Сумарне споживання: {float(summary['value']):.2f}",
            f"Вартість споживання: {float(summary['cost']):.2f} грн",
        ]
    )

    return "\n".join(lines) + "\n"


def format_report(
    records: list[dict[str, object]],
    threshold: float = DEFAULT_THRESHOLD,
) -> str:
    """Формує звіт словникової моделі для сумісності з Lab 6."""
    totals = sum_by_meter(records)
    meters = unique_meters(records)
    maximum = max_reading(records)

    maximum_data = None

    if maximum is not None:
        maximum_data = (
            str(maximum["meter"]),
            str(maximum["date"]),
            float(maximum["value"]),
        )

    summary = summarize(
        records,
        "value",
        "cost",
        threshold=threshold,
    )

    return _render_report(
        count=len(records),
        totals=totals,
        meters=meters,
        maximum=maximum_data,
        cost=total_cost(records),
        summary=summary,
        threshold=threshold,
    )


def format_object_report(
    readings: list[Reading],
    threshold: float = DEFAULT_THRESHOLD,
) -> str:
    """Формує звіт на основі об'єктної моделі Lab 7."""
    totals = sum_readings_by_meter(readings)
    meters = unique_reading_meters(readings)
    maximum = max_object_reading(readings)

    maximum_data = None

    if maximum is not None:
        maximum_data = (
            maximum.meter,
            maximum.date.isoformat(),
            maximum.value,
        )

    summary = summarize_object_metrics(
        readings,
        "value",
        "cost",
        threshold=threshold,
    )

    return _render_report(
        count=len(readings),
        totals=totals,
        meters=meters,
        maximum=maximum_data,
        cost=total_reading_cost(readings),
        summary=summary,
        threshold=threshold,
    )


def write_report(path: Path, text: str) -> None:
    """Створює вихідний каталог і записує звіт у UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
