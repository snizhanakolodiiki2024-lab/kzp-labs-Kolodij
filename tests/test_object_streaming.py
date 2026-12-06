"""Тести потокового аналізу об'єктної моделі Lab 7."""

from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.benchmark import results_match
from kzp_lab06.errors import DataError
from kzp_lab06.models import WaterReading
from kzp_lab06.streaming import (
    analyze_dictionary_in_memory,
    analyze_in_memory,
    analyze_streaming,
)


@pytest.mark.parametrize("batch_size", [1, 2, 6, 1024])
def test_object_streaming_compatibility(batch_size):
    path = Path("data/input.csv")

    dictionary_result = analyze_dictionary_in_memory(path)
    object_result = analyze_in_memory(path)

    streaming_result = analyze_streaming(
        path,
        batch_size=batch_size,
    )

    assert results_match(dictionary_result, object_result)
    assert results_match(object_result, streaming_result)

    assert streaming_result["count"] == 6
    assert streaming_result["total_value"] == pytest.approx(384.75)
    assert streaming_result["total_cost"] == pytest.approx(2876.805)
    assert len(streaming_result["meters"]) == 5
    assert streaming_result["filtered"]["count"] == 2


def test_object_streaming_empty_csv(tmp_path):
    path = tmp_path / "empty.csv"

    path.write_text(
        "meter,date,value,tariff\n",
        encoding="utf-8",
    )

    result = analyze_streaming(path)

    assert results_match(analyze_in_memory(path), result)

    assert result["count"] == 0
    assert result["total_value"] == 0.0
    assert result["total_cost"] == 0.0
    assert result["maximum"] is None
    assert result["totals"] == {}
    assert result["meters"] == []


@pytest.mark.parametrize("batch_size", [0, -1])
def test_object_streaming_invalid_batch_size(batch_size):
    with pytest.raises(ValueError, match="Розмір порції"):
        analyze_streaming(
            Path("data/input.csv"),
            batch_size=batch_size,
        )


def test_object_streaming_invalid_csv(tmp_path):
    path = tmp_path / "invalid.csv"

    path.write_text(
        "meter,date,value,tariff\nВодомір-1,2026-11-01,10,35.2\nВодомір-2,2026-11-02,abc,35.2\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 3.*value") as error:
        analyze_streaming(path, batch_size=1)

    assert isinstance(error.value.__cause__, ValueError)


def test_streaming_uses_polymorphic_cost(monkeypatch):
    reading = WaterReading(
        "Водомір-1",
        date(2026, 11, 1),
        100.0,
        30.0,
        wastewater_tariff=5.0,
    )

    def fake_iter_readings(path):
        yield reading

    monkeypatch.setattr(
        "kzp_lab06.streaming.iter_readings",
        fake_iter_readings,
    )

    result = analyze_streaming(
        Path("unused.csv"),
        batch_size=1,
    )

    assert result["count"] == 1
    assert result["total_cost"] == pytest.approx(3500.0)
    assert result["filtered"]["cost"] == pytest.approx(3500.0)
