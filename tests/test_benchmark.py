import csv

import pytest

from benchmarks.benchmark_scheduling import (
    generate_processes,
    run_benchmarks,
)


def test_generate_processes_is_deterministic():
    first = generate_processes(20, seed=123)
    second = generate_processes(20, seed=123)

    assert first == second
    assert len(first) == 20
    assert len({process.pid for process in first}) == 20


def test_generate_processes_rejects_invalid_count():
    with pytest.raises(ValueError, match="positive integer"):
        generate_processes(0)

    with pytest.raises(ValueError, match="positive integer"):
        generate_processes(-5)


def test_run_benchmarks_returns_both_algorithms():
    rows = run_benchmarks(
        process_counts=[10, 20],
        repetitions=2,
        warmups=0,
        seed=42,
    )

    assert len(rows) == 4

    for count in (10, 20):
        matching = [
            row for row in rows
            if row["process_count"] == count
        ]

        assert {row["algorithm"] for row in matching} == {
            "FCFS",
            "SJF Non-preemptive",
        }

        for row in matching:
            assert row["median_time_ms"] >= 0
            assert row["mean_time_ms"] >= 0
            assert row["average_waiting_time"] >= 0
            assert row["average_turnaround_time"] > 0
            assert row["average_response_time"] >= 0


def test_run_benchmarks_writes_csv(tmp_path):
    output_file = tmp_path / "results" / "benchmark.csv"

    rows = run_benchmarks(
        process_counts=[8],
        repetitions=1,
        warmups=0,
        seed=99,
        output_path=output_file,
    )

    assert output_file.exists()

    with output_file.open(
        "r",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        saved_rows = list(csv.DictReader(file))

    assert len(saved_rows) == 2
    assert len(rows) == 2
    assert {row["algorithm"] for row in saved_rows} == {
        "FCFS",
        "SJF Non-preemptive",
    }
