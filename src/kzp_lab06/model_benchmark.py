"""Порівняння пам'яті словникової та об'єктної моделей."""

from dataclasses import dataclass
from pathlib import Path

from .benchmark import (
    BATCH_SIZE,
    RECORD_COUNT,
    generate_large_csv,
    measure,
    results_match,
)
from .loader import load_readings, load_records
from .streaming import (
    analyze_dictionary_in_memory,
    analyze_in_memory,
    analyze_streaming,
)


@dataclass(frozen=True)
class Measurement:
    """Незмінний результат вимірювання пам'яті та часу."""

    result: dict[str, object]
    peak_bytes: int
    elapsed_seconds: float

    @property
    def peak_mib(self) -> float:
        """Повертає пікову пам'ять у MiB."""
        return self.peak_bytes / 1024**2


def compare_models(
    path: Path,
    batch_size: int = BATCH_SIZE,
) -> dict[str, Measurement]:
    """Порівнює завантаження та аналіз однакового CSV."""
    dictionary_loading = Measurement(*measure(lambda: {"count": len(load_records(path))}))

    object_loading = Measurement(*measure(lambda: {"count": len(load_readings(path))}))

    dictionary_analysis = Measurement(*measure(lambda: analyze_dictionary_in_memory(path)))

    object_analysis = Measurement(*measure(lambda: analyze_in_memory(path)))

    streaming_analysis = Measurement(
        *measure(
            lambda: analyze_streaming(
                path,
                batch_size=batch_size,
            )
        )
    )

    return {
        "dictionary_loading": dictionary_loading,
        "object_loading": object_loading,
        "dictionary_analysis": dictionary_analysis,
        "object_analysis": object_analysis,
        "streaming_analysis": streaming_analysis,
    }


def comparisons_match(
    measurements: dict[str, Measurement],
) -> bool:
    """Перевіряє еквівалентність результатів усіх підходів."""
    dictionary = measurements["dictionary_analysis"].result
    objects = measurements["object_analysis"].result
    streaming = measurements["streaming_analysis"].result

    expected_count = dictionary["count"]

    counts_match = all(
        measurement.result["count"] == expected_count for measurement in measurements.values()
    )

    return counts_match and results_match(dictionary, objects) and results_match(objects, streaming)


def memory_change(
    baseline: Measurement,
    alternative: Measurement,
) -> float:
    """Обчислює відсоткову зміну пікової пам'яті."""
    return (alternative.peak_bytes - baseline.peak_bytes) / baseline.peak_bytes * 100


def print_measurement(
    title: str,
    measurement: Measurement,
) -> None:
    """Виводить результат окремого вимірювання."""
    print(f"\n{title}")
    print(f"Peak memory: {measurement.peak_mib:.3f} MiB")
    print(f"Execution time: {measurement.elapsed_seconds:.3f} s")


def main() -> int:
    """Запускає експеримент порівняння моделей Lab 6 та Lab 7."""
    source = Path("data/input.csv")
    target = Path("reports/lab7-large-input.csv")

    generate_large_csv(
        source,
        target,
        count=RECORD_COUNT,
    )

    measurements = compare_models(
        target,
        batch_size=BATCH_SIZE,
    )

    dictionary_loading = measurements["dictionary_loading"]
    object_loading = measurements["object_loading"]
    dictionary_analysis = measurements["dictionary_analysis"]
    object_analysis = measurements["object_analysis"]
    streaming_analysis = measurements["streaming_analysis"]

    equal = comparisons_match(measurements)

    loading_change = memory_change(
        dictionary_loading,
        object_loading,
    )

    analysis_change = memory_change(
        dictionary_analysis,
        object_analysis,
    )

    streaming_reduction = -memory_change(
        object_analysis,
        streaming_analysis,
    )

    result = object_analysis.result

    print("LAB 7 MODEL MEMORY BENCHMARK")
    print("-" * 50)

    print(f"Records: {result['count']}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"CSV size: {target.stat().st_size / 1024**2:.2f} MiB")

    print("\nEXPERIMENT 1: DATA LOADING")

    print_measurement(
        "DICTIONARY LOADING",
        dictionary_loading,
    )

    print_measurement(
        "OBJECT LOADING",
        object_loading,
    )

    print(f"\nObject loading memory change: {loading_change:+.2f}%")

    print("\nEXPERIMENT 2: FULL ANALYSIS")

    print_measurement(
        "DICTIONARY IN-MEMORY ANALYSIS",
        dictionary_analysis,
    )

    print_measurement(
        "OBJECT IN-MEMORY ANALYSIS",
        object_analysis,
    )

    print_measurement(
        "OBJECT STREAMING ANALYSIS",
        streaming_analysis,
    )

    print("\nCOMPARISON")
    print(f"Results match: {equal}")
    print(f"Object analysis memory change: {analysis_change:+.2f}%")
    print(f"Streaming memory reduction: {streaming_reduction:.2f}%")

    print("\nCONTROL RESULTS")
    print(f"Total consumption: {result['total_value']:.2f}")
    print(f"Total cost: {result['total_cost']:.2f}")
    print(f"Unique meters: {len(result['meters'])}")

    return 0 if equal else 1


if __name__ == "__main__":
    raise SystemExit(main())
