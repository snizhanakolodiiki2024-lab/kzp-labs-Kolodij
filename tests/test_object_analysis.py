"""Тести поліморфного аналізу комунальних показників."""

from datetime import date

import pytest

from kzp_lab06.analysis import summarize_readings
from kzp_lab06.models import ElectricityReading, Reading, ReadingSummary, WaterReading


def test_summarize_different_subtypes():
    readings = [
        ElectricityReading("Electricity-1", date(2026, 11, 1), 100.0, 4.0),
        WaterReading("Water-1", date(2026, 11, 2), 10.0, 30.0, 5.0),
    ]

    summary = summarize_readings(readings)

    assert summary.count == 2
    assert summary.total_cost == pytest.approx(750.0)
    assert dict(summary.cost_by_meter) == pytest.approx(
        {
            "Electricity-1": 400.0,
            "Water-1": 350.0,
        }
    )


def test_summarize_six_readings():
    reading_date = date(2026, 11, 1)

    readings = [
        ElectricityReading("Електролічильник-1", reading_date, 125.5, 4.32),
        WaterReading("Водомір-1", reading_date, 35.25, 35.2),
        Reading("Газовий-лічильник-1", reading_date, 25.5, 7.96),
        ElectricityReading("Електролічильник-2", reading_date, 80.75, 4.32),
        Reading("Резервний лічильник", reading_date, 42.75, 5.1),
        ElectricityReading("Електролічильник-1", reading_date, 75.0, 4.32),
    ]

    summary = summarize_readings(readings)
    costs = dict(summary.cost_by_meter)

    assert summary.count == 6
    assert len(costs) == 5
    assert summary.total_cost == pytest.approx(2876.805)
    assert costs["Електролічильник-1"] == pytest.approx(866.16)
    assert costs["Водомір-1"] == pytest.approx(1240.8)


def test_summarize_empty_readings():
    summary = summarize_readings([])

    assert summary == ReadingSummary(
        count=0,
        total_cost=0.0,
        cost_by_meter=(),
    )


def test_summarize_duck_typing():
    class CustomReading:
        @property
        def meter(self) -> str:
            return "Custom-1"

        def cost(self) -> float:
            return 25.0

    summary = summarize_readings([CustomReading()])

    assert summary.count == 1
    assert summary.total_cost == 25.0
    assert summary.cost_by_meter == (("Custom-1", 25.0),)
