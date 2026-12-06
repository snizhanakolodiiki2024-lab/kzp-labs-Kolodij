"""Тести розширеного протоколу комунальних показників."""

from dataclasses import dataclass
from datetime import date

import pytest

from kzp_lab06.analysis import (
    filter_readings_above_threshold,
    max_object_reading,
    sum_readings_by_meter,
    summarize_object_metrics,
    summarize_readings,
    total_reading_cost,
    unique_reading_meters,
)
from kzp_lab06.models import (
    DetailedReadingProtocol,
    ElectricityReading,
    Reading,
    WaterReading,
)


@pytest.mark.parametrize(
    "reading_type",
    [Reading, ElectricityReading, WaterReading],
)
def test_reading_implements_detailed_protocol(reading_type):
    reading = reading_type(
        "Meter-1",
        date(2026, 11, 1),
        100.0,
        4.0,
    )

    assert isinstance(reading, DetailedReadingProtocol)


def test_analysis_accepts_independent_object():
    @dataclass(frozen=True)
    class CustomReading:
        meter: str
        date: date
        value: float
        tariff: float

        def cost(self) -> float:
            """Обчислює вартість показника."""
            return self.value * self.tariff

    first = CustomReading(
        "Custom-1",
        date(2026, 11, 1),
        100.0,
        4.0,
    )

    second = CustomReading(
        "Custom-2",
        date(2026, 11, 2),
        50.0,
        3.0,
    )

    readings = [first, second]

    assert isinstance(first, DetailedReadingProtocol)
    assert not isinstance(first, Reading)

    assert filter_readings_above_threshold(readings) == [first]

    assert sum_readings_by_meter(readings) == {
        "Custom-1": 100.0,
        "Custom-2": 50.0,
    }

    assert unique_reading_meters(readings) == {
        "Custom-1",
        "Custom-2",
    }

    assert total_reading_cost(readings) == pytest.approx(550.0)

    assert max_object_reading(readings) is first

    result = summarize_object_metrics(
        readings,
        "value",
        "cost",
    )

    assert result == {
        "count": 1,
        "value": 100.0,
        "cost": 400.0,
    }


def test_minimal_protocol_remains_compatible():
    class MinimalReading:
        @property
        def meter(self) -> str:
            return "Minimal-1"

        def cost(self) -> float:
            return 25.0

    reading = MinimalReading()

    assert not isinstance(reading, DetailedReadingProtocol)

    summary = summarize_readings([reading])

    assert summary.count == 1
    assert summary.total_cost == 25.0
    assert summary.cost_by_meter == (("Minimal-1", 25.0),)
