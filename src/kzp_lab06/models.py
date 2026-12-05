"""Об'єктна модель комунальних показників."""

import math
from dataclasses import dataclass
from datetime import date
from typing import Protocol


class Reading:
    """Базовий клас комунального показника."""

    def __init__(
        self,
        meter: str,
        reading_date: date,
        value: float,
        tariff: float,
    ) -> None:
        if not isinstance(meter, str) or not meter.strip():
            raise ValueError("Назва лічильника не може бути порожньою")

        if not isinstance(reading_date, date):
            raise ValueError("Дата повинна мати тип datetime.date")

        self._meter = meter.strip()
        self._date = reading_date
        self.value = value
        self.tariff = tariff

    @property
    def meter(self) -> str:
        """Повертає назву лічильника."""
        return self._meter

    @property
    def date(self) -> date:
        """Повертає дату показника."""
        return self._date

    @property
    def value(self) -> float:
        """Повертає значення споживання."""
        return self._value

    @value.setter
    def value(self, value: float) -> None:
        """Перевіряє та встановлює значення споживання."""
        self._value = self._validate_number(value, "value")

    @property
    def tariff(self) -> float:
        """Повертає тариф."""
        return self._tariff

    @tariff.setter
    def tariff(self, tariff: float) -> None:
        """Перевіряє та встановлює тариф."""
        self._tariff = self._validate_number(tariff, "tariff")

    @staticmethod
    def _validate_number(value: float, field: str) -> float:
        """Перевіряє коректність числового поля."""
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"Поле {field} має бути числом")

        if not math.isfinite(value):
            raise ValueError(f"Поле {field} має бути скінченним числом")

        if value < 0:
            raise ValueError(f"Поле {field} не може бути від'ємним")

        return float(value)

    def cost(self) -> float:
        """Обчислює вартість споживання."""
        return self.value * self.tariff


@dataclass(frozen=True)
class ReadingSummary:
    """Незмінний підсумок аналізу комунальних показників."""

    count: int
    total_cost: float
    cost_by_meter: tuple[tuple[str, float], ...]


class ElectricityReading(Reading):
    """Показник споживання електроенергії."""

    def __init__(
        self,
        meter: str,
        reading_date: date,
        value: float,
        tariff: float,
    ) -> None:
        super().__init__(meter, reading_date, value, tariff)

    def cost(self) -> float:
        """Обчислює вартість електроенергії."""
        return self.value * self.tariff


class WaterReading(Reading):
    """Показник споживання води."""

    def __init__(
        self,
        meter: str,
        reading_date: date,
        value: float,
        tariff: float,
        wastewater_tariff: float = 0.0,
    ) -> None:
        super().__init__(meter, reading_date, value, tariff)
        self._wastewater_tariff = self._validate_number(
            wastewater_tariff,
            "wastewater_tariff",
        )

    @property
    def wastewater_tariff(self) -> float:
        """Повертає додатковий тариф водовідведення."""
        return self._wastewater_tariff

    def cost(self) -> float:
        """Обчислює вартість водопостачання та водовідведення."""
        return self.value * (self.tariff + self.wastewater_tariff)


class ReadingProtocol(Protocol):
    """Спільний контракт комунальних показників."""

    @property
    def meter(self) -> str:
        """Повертає назву лічильника."""
        ...

    def cost(self) -> float:
        """Повертає вартість споживання."""
        ...
