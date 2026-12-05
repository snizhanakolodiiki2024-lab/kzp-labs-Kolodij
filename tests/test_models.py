"""Тести об'єктної моделі комунальних показників."""

from dataclasses import FrozenInstanceError
from datetime import date
import pytest

from kzp_lab06.models import ElectricityReading, Reading, ReadingSummary, WaterReading


def test_reading_creation():
    reading = Reading(
        "Електролічильник-1",
        date(2026, 11, 1),
        125.5,
        4.32,
    )

    assert reading.meter == "Електролічильник-1"
    assert reading.date == date(2026, 11, 1)
    assert reading.value == 125.5
    assert reading.tariff == 4.32
    assert reading.cost() == pytest.approx(542.16)


@pytest.mark.parametrize("field", ["value", "tariff"])
@pytest.mark.parametrize("new_value", [0.0, 75.0, 100.0])
def test_valid_setter(field, new_value):
    reading = Reading("Meter-1", date(2026, 11, 1), 50.0, 4.32)

    setattr(reading, field, new_value)

    assert getattr(reading, field) == new_value


@pytest.mark.parametrize("field", ["value", "tariff"])
@pytest.mark.parametrize(
    "invalid_value",
    [-1.0, float("nan"), float("inf"), float("-inf"), "abc", None, True],
)
def test_invalid_setter(field, invalid_value):
    reading = Reading("Meter-1", date(2026, 11, 1), 50.0, 4.32)
    previous_value = getattr(reading, field)

    with pytest.raises(ValueError):
        setattr(reading, field, invalid_value)

    assert getattr(reading, field) == previous_value


@pytest.mark.parametrize("meter", ["", "   ", None])
def test_invalid_meter(meter):
    with pytest.raises(ValueError):
        Reading(meter, date(2026, 11, 1), 50.0, 4.32)


def test_invalid_date():
    with pytest.raises(ValueError):
        Reading("Meter-1", "2026-11-01", 50.0, 4.32)


def test_negative_initial_value():
    with pytest.raises(ValueError):
        Reading("Meter-1", date(2026, 11, 1), -1.0, 4.32)


def test_negative_initial_tariff():
    with pytest.raises(ValueError):
        Reading("Meter-1", date(2026, 11, 1), 50.0, -1.0)


def test_zero_cost():
    reading = Reading("Meter-1", date(2026, 11, 1), 0.0, 4.32)

    assert reading.cost() == 0.0


def test_reading_summary_creation_and_equality():
    first = ReadingSummary(
        count=2,
        total_cost=150.0,
        cost_by_meter=(("Meter-1", 100.0), ("Meter-2", 50.0)),
    )

    second = ReadingSummary(
        count=2,
        total_cost=150.0,
        cost_by_meter=(("Meter-1", 100.0), ("Meter-2", 50.0)),
    )

    assert first.count == 2
    assert first.total_cost == 150.0
    assert first.cost_by_meter == (
        ("Meter-1", 100.0),
        ("Meter-2", 50.0),
    )
    assert first == second


def test_reading_summary_is_frozen():
    summary = ReadingSummary(
        count=0,
        total_cost=0.0,
        cost_by_meter=(),
    )

    with pytest.raises(FrozenInstanceError):
        summary.count = 1


def test_electricity_reading():
    reading = ElectricityReading(
        "Електролічильник-1",
        date(2026, 11, 1),
        125.5,
        4.32,
    )

    assert isinstance(reading, Reading)
    assert reading.value == 125.5
    assert reading.tariff == 4.32
    assert reading.cost() == pytest.approx(542.16)


def test_water_reading_default_tariff():
    reading = WaterReading(
        "Водомір-1",
        date(2026, 11, 2),
        10.0,
        35.2,
    )

    assert isinstance(reading, Reading)
    assert reading.wastewater_tariff == 0.0
    assert reading.cost() == pytest.approx(352.0)


def test_water_reading_with_wastewater_tariff():
    reading = WaterReading(
        "Водомір-1",
        date(2026, 11, 2),
        10.0,
        35.2,
        wastewater_tariff=5.0,
    )

    assert reading.wastewater_tariff == 5.0
    assert reading.cost() == pytest.approx(402.0)


@pytest.mark.parametrize(
    "invalid_tariff",
    [-1.0, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_wastewater_tariff(invalid_tariff):
    with pytest.raises(ValueError):
        WaterReading(
            "Водомір-1",
            date(2026, 11, 2),
            10.0,
            35.2,
            wastewater_tariff=invalid_tariff,
        )
