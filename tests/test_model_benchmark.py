"""Тести порівняння словникової та об'єктної моделей."""

from pathlib import Path

import pytest

from kzp_lab06.benchmark import generate_large_csv
from kzp_lab06.model_benchmark import (
    Measurement,
    compare_models,
    comparisons_match,
    main,
    memory_change,
)


@pytest.mark.parametrize("count", [0, 6, 100])
def test_compare_models(tmp_path, count):
    source = Path("data/input.csv")
    target = tmp_path / "benchmark.csv"

    original_csv = source.read_bytes()

    generate_large_csv(source, target, count=count)

    measurements = compare_models(
        target,
        batch_size=4,
    )

    assert len(measurements) == 5
    assert comparisons_match(measurements)

    for measurement in measurements.values():
        assert measurement.result["count"] == count
        assert measurement.peak_bytes > 0
        assert measurement.peak_mib > 0
        assert measurement.elapsed_seconds >= 0

    assert source.read_bytes() == original_csv


def test_measurement_peak_mib():
    measurement = Measurement(
        result={"count": 6},
        peak_bytes=1024**2,
        elapsed_seconds=0.5,
    )

    assert measurement.peak_mib == pytest.approx(1.0)


@pytest.mark.parametrize(
    "alternative_peak, expected",
    [
        (500, -50.0),
        (1000, 0.0),
        (1500, 50.0),
    ],
)
def test_memory_change(alternative_peak, expected):
    baseline = Measurement(
        result={},
        peak_bytes=1000,
        elapsed_seconds=1.0,
    )

    alternative = Measurement(
        result={},
        peak_bytes=alternative_peak,
        elapsed_seconds=1.0,
    )

    assert memory_change(
        baseline,
        alternative,
    ) == pytest.approx(expected)


def test_comparisons_detect_different_counts(tmp_path):
    source = Path("data/input.csv")
    target = tmp_path / "benchmark.csv"

    generate_large_csv(source, target, count=6)

    measurements = compare_models(target)

    measurements["object_loading"] = Measurement(
        result={"count": 5},
        peak_bytes=1000,
        elapsed_seconds=0.1,
    )

    assert not comparisons_match(measurements)


def test_comparisons_detect_different_costs(tmp_path):
    source = Path("data/input.csv")
    target = tmp_path / "benchmark.csv"

    generate_large_csv(source, target, count=6)

    measurements = compare_models(target)

    original = measurements["object_analysis"]
    changed_result = dict(original.result)
    changed_result["total_cost"] = -1.0

    measurements["object_analysis"] = Measurement(
        result=changed_result,
        peak_bytes=original.peak_bytes,
        elapsed_seconds=original.elapsed_seconds,
    )

    assert not comparisons_match(measurements)


def test_model_benchmark_main(tmp_path, monkeypatch, capsys):
    source_data = Path("data/input.csv").read_bytes()

    data_dir = tmp_path / "data"
    data_dir.mkdir()

    (data_dir / "input.csv").write_bytes(source_data)

    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(
        "kzp_lab06.model_benchmark.RECORD_COUNT",
        100,
    )

    assert main() == 0

    output = capsys.readouterr().out

    assert "LAB 7 MODEL MEMORY BENCHMARK" in output
    assert "Records: 100" in output
    assert "DICTIONARY LOADING" in output
    assert "OBJECT LOADING" in output
    assert "OBJECT STREAMING ANALYSIS" in output
    assert "Results match: True" in output

    assert Path("reports/lab7-large-input.csv").exists()
