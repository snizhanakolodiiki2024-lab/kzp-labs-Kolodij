"""Тести поліморфного аналізу комунальних показників."""

from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.analysis import (
    filter_above_threshold,
    filter_readings_above_threshold,
    max_object_reading,
    max_reading,
    sum_by_meter,
    sum_readings_by_meter,
    summarize,
    summarize_object_metrics,
    summarize_readings,
    total_cost,
    total_reading_cost,
    unique_meters,
    unique_reading_meters,
)
from kzp_lab06.loader import load_readings, load_records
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


def test_object_filter_compatibility():
    path = Path("data/input.csv")
    records = load_records(path)
    readings = load_readings(path)

    expected = filter_above_threshold(records)
    actual = filter_readings_above_threshold(readings)

    assert len(actual) == len(expected) == 2
    assert [reading.value for reading in actual] == [record["value"] for record in expected]


def test_object_sum_by_meter_compatibility():
    path = Path("data/input.csv")

    expected = sum_by_meter(load_records(path))
    actual = sum_readings_by_meter(load_readings(path))

    assert actual == pytest.approx(expected)


def test_object_unique_meters_compatibility():
    path = Path("data/input.csv")

    expected = unique_meters(load_records(path))
    actual = unique_reading_meters(load_readings(path))

    assert actual == expected
    assert len(actual) == 5


def test_object_total_cost_compatibility():
    path = Path("data/input.csv")

    expected = total_cost(load_records(path))
    actual = total_reading_cost(load_readings(path))

    assert actual == pytest.approx(expected)


def test_object_max_reading_compatibility():
    path = Path("data/input.csv")

    expected = max_reading(load_records(path))
    actual = max_object_reading(load_readings(path))

    assert expected is not None
    assert actual is not None

    assert actual.meter == expected["meter"]
    assert actual.date == expected["date"]
    assert actual.value == expected["value"]
    assert actual.tariff == expected["tariff"]


@pytest.mark.parametrize(
    "threshold",
    [0.0, 75.0, 100.0, 125.5, 200.0],
)
def test_object_summary_compatibility(threshold):
    path = Path("data/input.csv")

    expected = summarize(
        load_records(path),
        "value",
        "cost",
        threshold=threshold,
    )

    actual = summarize_object_metrics(
        load_readings(path),
        "value",
        "cost",
        threshold=threshold,
    )

    assert actual == pytest.approx(expected)


def test_object_summary_custom_labels():
    readings = load_readings(Path("data/input.csv"))

    result = summarize_object_metrics(
        readings,
        "value",
        "cost",
        threshold=75.0,
        value="Consumption",
        cost="Cost",
    )

    assert result == pytest.approx(
        {
            "count": 2,
            "Consumption": 206.25,
            "Cost": 891.0,
        }
    )


def test_object_analysis_empty_input():
    assert filter_readings_above_threshold([]) == []
    assert sum_readings_by_meter([]) == {}
    assert unique_reading_meters([]) == set()
    assert total_reading_cost([]) == 0.0
    assert max_object_reading([]) is None

    assert summarize_object_metrics(
        [],
        "value",
        "cost",
    ) == {
        "count": 0,
        "value": 0.0,
        "cost": 0.0,
    }


def test_object_summary_invalid_metric():
    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize_object_metrics([], "unknown")


def test_object_summary_duplicate_label():
    with pytest.raises(
        ValueError,
        match="Повторювана назва показника",
    ):
        summarize_object_metrics(
            [],
            "value",
            "cost",
            value="total",
            cost="total",
        )


def test_object_cost_uses_polymorphism():
    readings = [
        ElectricityReading(
            "Electricity-1",
            date(2026, 11, 1),
            100.0,
            4.0,
        ),
        WaterReading(
            "Water-1",
            date(2026, 11, 1),
            10.0,
            30.0,
            wastewater_tariff=5.0,
        ),
    ]

    assert total_reading_cost(readings) == pytest.approx(750.0)
