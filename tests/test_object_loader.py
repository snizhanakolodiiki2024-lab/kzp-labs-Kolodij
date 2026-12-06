"""Тести завантаження об'єктів комунальних показників із CSV."""

from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.analysis import summarize_readings
from kzp_lab06.errors import DataError
from kzp_lab06.loader import create_reading, iter_readings, load_readings
from kzp_lab06.models import ElectricityReading, Reading, WaterReading


def test_load_readings_from_control_csv():
    readings = load_readings(Path("data/input.csv"))

    assert len(readings) == 6
    assert all(isinstance(reading, Reading) for reading in readings)

    assert isinstance(readings[0], ElectricityReading)
    assert isinstance(readings[1], WaterReading)
    assert type(readings[2]) is Reading
    assert isinstance(readings[3], ElectricityReading)
    assert type(readings[4]) is Reading
    assert isinstance(readings[5], ElectricityReading)

    assert readings[0].meter == "Електролічильник-1"
    assert readings[0].date == date(2026, 11, 1)
    assert readings[0].value == 125.5
    assert readings[0].tariff == 4.32
    assert "\n" in readings[4].meter


def test_control_csv_object_summary():
    readings = load_readings(Path("data/input.csv"))
    summary = summarize_readings(readings)

    assert summary.count == 6
    assert len(summary.cost_by_meter) == 5
    assert summary.total_cost == pytest.approx(2876.805)

    costs = dict(summary.cost_by_meter)

    assert costs["Електролічильник-1"] == pytest.approx(866.16)
    assert costs["Водомір-1"] == pytest.approx(1240.8)


def test_load_readings_empty_input(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(
        "meter,date,value,tariff\n",
        encoding="utf-8",
    )

    assert load_readings(path) == []


def test_load_readings_invalid_number(tmp_path):
    path = tmp_path / "invalid.csv"
    path.write_text(
        "meter,date,value,tariff\nMeter-1,2026-11-01,abc,4.32\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2.*value") as error:
        load_readings(path)

    assert isinstance(error.value.__cause__, ValueError)


def test_load_readings_invalid_header(tmp_path):
    path = tmp_path / "invalid-header.csv"
    path.write_text(
        "meter,date,value\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Некоректний заголовок CSV"):
        load_readings(path)


def test_iter_readings():
    iterator = iter_readings(Path("data/input.csv"))

    assert iter(iterator) is iterator

    first = next(iterator)

    assert isinstance(first, ElectricityReading)
    assert first.value == 125.5
    assert len(list(iterator)) == 5


def test_create_reading_case_insensitive():
    reading = create_reading(
        "ВОДОМІР-1",
        date(2026, 11, 1),
        10.0,
        35.2,
    )

    assert isinstance(reading, WaterReading)
    assert reading.cost() == pytest.approx(352.0)
