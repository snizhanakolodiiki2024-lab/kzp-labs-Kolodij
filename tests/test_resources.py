"""Тести контекстного менеджера та звільнення ресурсів."""

from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import iter_readings, iter_records, load_readings
from kzp_lab06.resources import CsvSource


def test_csv_source_closes_file(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("Комунальні показники", encoding="utf-8")

    with CsvSource(path) as source:
        assert not source.closed
        assert source.read() == "Комунальні показники"

    assert source.closed


def test_csv_source_closes_file_on_exception(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("test", encoding="utf-8")

    with pytest.raises(ValueError, match="Контрольна помилка"):
        with CsvSource(path) as source:
            assert not source.closed
            raise ValueError("Контрольна помилка")

    assert source.closed


def test_csv_source_rejects_nested_open(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("test", encoding="utf-8")

    manager = CsvSource(path)

    with manager as source:
        with pytest.raises(RuntimeError, match="CSV-файл уже відкрито"):
            with manager:
                pass

        assert not source.closed

    assert source.closed

    with manager as reopened:
        assert not reopened.closed
        assert reopened.read() == "test"

    assert reopened.closed


def test_csv_source_missing_file(tmp_path):
    path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        with CsvSource(path):
            pass


def test_loader_closes_file_after_success(tmp_path, monkeypatch):
    path = tmp_path / "valid.csv"
    path.write_text(
        "meter,date,value,tariff\nВодомір-1,2026-11-01,10,35.2\n",
        encoding="utf-8",
    )

    opened_files = []
    original_open = Path.open

    def tracked_open(self, *args, **kwargs):
        source = original_open(self, *args, **kwargs)
        opened_files.append(source)
        return source

    monkeypatch.setattr(Path, "open", tracked_open)

    readings = load_readings(path)

    assert len(readings) == 1
    assert readings[0].cost() == pytest.approx(352.0)
    assert len(opened_files) == 1
    assert opened_files[0].closed


def test_loader_closes_file_after_data_error(tmp_path, monkeypatch):
    path = tmp_path / "invalid.csv"
    path.write_text(
        "meter,date,value,tariff\nВодомір-1,2026-11-01,abc,35.2\n",
        encoding="utf-8",
    )

    opened_files = []
    original_open = Path.open

    def tracked_open(self, *args, **kwargs):
        source = original_open(self, *args, **kwargs)
        opened_files.append(source)
        return source

    monkeypatch.setattr(Path, "open", tracked_open)

    with pytest.raises(DataError, match="Рядок 2.*value") as error:
        load_readings(path)

    assert isinstance(error.value.__cause__, ValueError)
    assert len(opened_files) == 1
    assert opened_files[0].closed


@pytest.mark.parametrize(
    "iterator_factory",
    [iter_records, iter_readings],
)
def test_loader_closes_file_when_generator_is_closed(
    tmp_path,
    monkeypatch,
    iterator_factory,
):
    path = tmp_path / "input.csv"
    path.write_text(
        "meter,date,value,tariff\nВодомір-1,2026-11-01,10,35.2\nВодомір-2,2026-11-02,20,35.2\n",
        encoding="utf-8",
    )

    opened_files = []
    original_open = Path.open

    def tracked_open(self, *args, **kwargs):
        source = original_open(self, *args, **kwargs)
        opened_files.append(source)
        return source

    monkeypatch.setattr(Path, "open", tracked_open)

    iterator = iterator_factory(path)

    try:
        next(iterator)

        assert len(opened_files) == 1
        assert not opened_files[0].closed
    finally:
        iterator.close()

    assert opened_files[0].closed
