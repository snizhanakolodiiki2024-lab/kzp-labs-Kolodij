"""Тести спеціальних методів об'єктної моделі."""

from datetime import date

import pytest

from kzp_lab06.models import ElectricityReading, Reading, WaterReading


READING_DATE = date(2026, 11, 1)


def test_reading_str():
    reading = Reading("Meter-1", READING_DATE, 100.0, 4.0)

    assert str(reading) == ("Meter-1: 2026-11-01, споживання 100.00, вартість 400.00 грн")


def test_reading_repr():
    reading = Reading("Meter-1", READING_DATE, 100.0, 4.0)

    result = repr(reading)

    assert result.startswith("Reading(")
    assert "meter='Meter-1'" in result
    assert "reading_date=datetime.date(2026, 11, 1)" in result
    assert "value=100.0" in result
    assert "tariff=4.0" in result


def test_electricity_reading_repr():
    reading = ElectricityReading("Electricity-1", READING_DATE, 100.0, 4.0)

    assert repr(reading).startswith("ElectricityReading(")


def test_water_reading_repr():
    reading = WaterReading("Water-1", READING_DATE, 10.0, 30.0, 5.0)

    result = repr(reading)

    assert result.startswith("WaterReading(")
    assert "wastewater_tariff=5.0" in result


@pytest.mark.parametrize(
    "reading_type",
    [Reading, ElectricityReading, WaterReading],
)
def test_duplicate_readings_are_equal(reading_type):
    first = reading_type("Meter-1", READING_DATE, 100.0, 4.0)
    second = reading_type("Meter-1", READING_DATE, 100.0, 4.0)

    assert first is not second
    assert first == second


@pytest.mark.parametrize(
    "meter, reading_date, value, tariff",
    [
        ("Meter-2", READING_DATE, 100.0, 4.0),
        ("Meter-1", date(2026, 11, 2), 100.0, 4.0),
        ("Meter-1", READING_DATE, 75.0, 4.0),
        ("Meter-1", READING_DATE, 100.0, 5.0),
    ],
)
def test_readings_with_different_fields_are_not_equal(meter, reading_date, value, tariff):
    first = Reading("Meter-1", READING_DATE, 100.0, 4.0)
    second = Reading(meter, reading_date, value, tariff)

    assert first != second


def test_readings_of_different_types_are_not_equal():
    first = ElectricityReading("Meter-1", READING_DATE, 100.0, 4.0)
    second = WaterReading("Meter-1", READING_DATE, 100.0, 4.0)

    assert first != second


def test_water_readings_with_different_wastewater_tariffs():
    first = WaterReading("Water-1", READING_DATE, 10.0, 30.0, 5.0)
    second = WaterReading("Water-1", READING_DATE, 10.0, 30.0, 7.0)

    assert first != second


def test_comparison_with_unrelated_type():
    reading = Reading("Meter-1", READING_DATE, 100.0, 4.0)

    assert reading.__eq__("Meter-1") is NotImplemented
    assert reading != "Meter-1"
    assert reading != None  # noqa: E711


def test_reading_sort_key():
    first = Reading("Meter-B", date(2026, 11, 2), 100.0, 4.0)
    second = Reading("Meter-B", READING_DATE, 50.0, 4.0)
    third = Reading("Meter-A", READING_DATE, 75.0, 4.0)
    fourth = Reading("Meter-A", READING_DATE, 25.0, 4.0)

    readings = [first, second, third, fourth]

    result = sorted(readings, key=Reading.sort_key)

    assert result == [fourth, third, second, first]
