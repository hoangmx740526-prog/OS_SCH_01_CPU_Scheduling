from __future__ import annotations

import argparse
import csv
import random
import statistics
from collections.abc import Iterable, Sequence
from pathlib import Path
from time import perf_counter_ns
from typing import Any, Callable

from src.algorithms.fcfs import fcfs_schedule
from src.algorithms.sjf import sjf_non_preemptive_schedule
from src.core.process import Process, SchedulingResult


AlgorithmFunction = Callable[[Sequence[Process]], SchedulingResult]

ALGORITHMS: tuple[tuple[str, AlgorithmFunction], ...] = (
    ("FCFS", fcfs_schedule),
    ("SJF Non-preemptive", sjf_non_preemptive_schedule),
)

CSV_FIELDS = [
    "seed",
    "process_count",
    "algorithm",
    "repetitions",
    "warmups",
    "median_time_ms",
    "mean_time_ms",
    "min_time_ms",
    "max_time_ms",
    "average_waiting_time",
    "average_turnaround_time",
    "average_response_time",
]


def generate_processes(count: int, seed: int = 2026) -> tuple[Process, ...]:
    """Generate a deterministic workload of unique CPU processes."""
    if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
        raise ValueError("Process count must be a positive integer.")

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("Seed must be an integer.")

    rng = random.Random(seed)
    max_arrival_time = count * 4

    return tuple(
        Process(
            pid=f"P{index + 1:06d}",
            arrival_time=rng.randint(0, max_arrival_time),
            burst_time=rng.randint(1, 20),
        )
        for index in range(count)
    )


def write_results_csv(
    rows: Sequence[dict[str, Any]],
    output_path: str | Path,
) -> Path:
    """Write benchmark result rows to a UTF-8 CSV file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return path


def run_benchmarks(
    process_counts: Iterable[int],
    repetitions: int = 7,
    warmups: int = 1,
    seed: int = 2026,
    output_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Benchmark both schedulers with identical deterministic workloads.

    Timing includes the complete scheduling function, including validation,
    scheduling, and metric construction. Workload generation and CSV writing
    are excluded from the timed interval.

    Scheduler execution order alternates on each repetition to reduce
    systematic order bias.
    """
    counts = tuple(process_counts)

    if not counts:
        raise ValueError("At least one process count is required.")

    if any(
        isinstance(count, bool)
        or not isinstance(count, int)
        or count <= 0
        for count in counts
    ):
        raise ValueError("Every process count must be a positive integer.")

    if len(set(counts)) != len(counts):
        raise ValueError("Process counts must not contain duplicates.")

    if (
        isinstance(repetitions, bool)
        or not isinstance(repetitions, int)
        or repetitions <= 0
    ):
        raise ValueError("Repetitions must be a positive integer.")

    if (
        isinstance(warmups, bool)
        or not isinstance(warmups, int)
        or warmups < 0
    ):
        raise ValueError("Warmups must be a non-negative integer.")

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("Seed must be an integer.")

    rows: list[dict[str, Any]] = []

    for count in counts:
        workload_seed = seed + count
        processes = generate_processes(count, workload_seed)

        timings: dict[str, list[int]] = {
            name: [] for name, _ in ALGORITHMS
        }
        latest_results: dict[str, SchedulingResult] = {}

        # Warm-up runs are deliberately excluded from measurements.
        for _ in range(warmups):
            for name, algorithm in ALGORITHMS:
                latest_results[name] = algorithm(processes)

        # Alternate execution order to reduce order-related timing bias.
        for repetition in range(repetitions):
            if repetition % 2 == 0:
                execution_order = ALGORITHMS
            else:
                execution_order = tuple(reversed(ALGORITHMS))

            for name, algorithm in execution_order:
                start_ns = perf_counter_ns()
                result = algorithm(processes)
                elapsed_ns = perf_counter_ns() - start_ns

                timings[name].append(elapsed_ns)
                latest_results[name] = result

        for name, _ in ALGORITHMS:
            result = latest_results[name]
            samples_ms = [
                elapsed / 1_000_000
                for elapsed in timings[name]
            ]

            rows.append(
                {
                    "seed": workload_seed,
                    "process_count": count,
                    "algorithm": name,
                    "repetitions": repetitions,
                    "warmups": warmups,
                    "median_time_ms": round(
                        statistics.median(samples_ms), 6
                    ),
                    "mean_time_ms": round(
                        statistics.fmean(samples_ms), 6
                    ),
                    "min_time_ms": round(min(samples_ms), 6),
                    "max_time_ms": round(max(samples_ms), 6),
                    "average_waiting_time": round(
                        result.average_waiting_time, 4
                    ),
                    "average_turnaround_time": round(
                        result.average_turnaround_time, 4
                    ),
                    "average_response_time": round(
                        result.average_response_time, 4
                    ),
                }
            )

    if output_path is not None:
        write_results_csv(rows, output_path)

    return rows


def parse_sizes(value: str) -> list[int]:
    """Parse a comma-separated list of positive process counts."""
    try:
        sizes = [int(part.strip()) for part in value.split(",")]
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Sizes must be comma-separated integers, for example 100,500,1000."
        ) from exc

    if not sizes or any(size <= 0 for size in sizes):
        raise argparse.ArgumentTypeError(
            "Every process count must be greater than zero."
        )

    if len(set(sizes)) != len(sizes):
        raise argparse.ArgumentTypeError(
            "Process counts must not contain duplicates."
        )

    return sizes


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark FCFS and SJF Non-preemptive CPU scheduling."
    )
    parser.add_argument(
        "--sizes",
        type=parse_sizes,
        default="100,500,1000,2500,5000",
        help="Comma-separated process counts.",
    )
    parser.add_argument(
        "--repetitions",
        type=int,
        default=7,
        help="Measured runs per algorithm and workload (default: 7).",
    )
    parser.add_argument(
        "--warmups",
        type=int,
        default=1,
        help="Unmeasured warm-up runs per algorithm (default: 1).",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=2026,
        help="Base random seed (default: 2026).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/benchmark_results.csv"),
        help="Destination CSV path.",
    )

    args = parser.parse_args()

    try:
        rows = run_benchmarks(
            process_counts=args.sizes,
            repetitions=args.repetitions,
            warmups=args.warmups,
            seed=args.seed,
            output_path=args.output,
        )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    print()
    print("FCFS vs SJF Non-preemptive Benchmark")
    print("-" * 105)
    print(
        f"{'Processes':>10}  {'Algorithm':<19}  "
        f"{'Median (ms)':>12}  {'Mean (ms)':>11}  "
        f"{'Avg Waiting':>12}  {'Avg Turnaround':>15}  {'Avg Response':>13}"
    )
    print("-" * 105)

    for row in rows:
        print(
            f"{row['process_count']:>10}  "
            f"{row['algorithm']:<19}  "
            f"{row['median_time_ms']:>12.6f}  "
            f"{row['mean_time_ms']:>11.6f}  "
            f"{row['average_waiting_time']:>12.4f}  "
            f"{row['average_turnaround_time']:>15.4f}  "
            f"{row['average_response_time']:>13.4f}"
        )

    print("-" * 105)
    print(f"Repetitions: {args.repetitions} | Warm-ups: {args.warmups}")
    print(f"CSV saved to: {args.output.resolve()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
