"""Тести об'єктного звіту та сумісності з Lab 6."""

import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.loader import load_readings, load_records
from kzp_lab06.models import WaterReading
from kzp_lab06.report import format_object_report, format_report


@pytest.mark.parametrize(
    "threshold",
    [0.0, 75.0, 100.0, 125.5, 200.0],
)
def test_object_report_compatibility(threshold):
    path = Path("data/input.csv")

    expected = format_report(load_records(path), threshold)
    actual = format_object_report(load_readings(path), threshold)

    assert actual == expected
    assert actual.encode("utf-8") == expected.encode("utf-8")


def test_empty_object_report():
    actual = format_object_report([])

    assert actual == format_report([])
    assert "Кількість записів: 0" in actual
    assert "Загальна вартість: 0.00 грн" in actual
    assert "Дані відсутні" in actual


def test_object_report_polymorphic_cost():
    readings = [
        WaterReading(
            "Водомір-1",
            date(2026, 11, 1),
            100.0,
            30.0,
            wastewater_tariff=5.0,
        ),
    ]

    report = format_object_report(readings)

    assert "Загальна вартість: 3500.00 грн" in report
    assert "Вартість споживання: 3500.00 грн" in report


def test_object_cli_report_compatibility(tmp_path):
    source = Path("data/input.csv")
    output = tmp_path / "summary.txt"

    original_csv = source.read_bytes()

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "kzp_lab06.cli",
            str(source),
            str(output),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )

    expected = format_report(load_records(source))

    assert result.returncode == 0
    assert result.stderr == ""
    assert output.exists()
    assert output.read_bytes() == expected.encode("utf-8")
    assert source.read_bytes() == original_csv
