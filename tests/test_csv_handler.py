import csv
from pathlib import Path

import pytest

from src.algorithms.fcfs import fcfs_schedule
from src.algorithms.sjf import sjf_non_preemptive_schedule
from src.core.process import Process
from src.utils.csv_handler import (
    RESULT_CSV_HEADERS,
    export_result_to_csv,
    load_processes_from_csv,
    save_processes_to_csv,
)


def test_load_sample_processes_csv():
    sample_path = (
        Path(__file__).resolve().parent.parent / "input" / "sample_processes.csv"
    )

    processes = load_processes_from_csv(sample_path)

    assert processes == (
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    )


def test_load_processes_handles_bom_whitespace_and_blank_lines(tmp_path: Path):
    csv_path = tmp_path / "processes.csv"
    csv_path.write_text(
        " pid , arrival_time , burst_time \n"
        "\n"
        " P1 , 0 , 5 \n"
        "   ,   ,   \n"
        " P2 , 3 , 2 \n",
        encoding="utf-8-sig",
    )

    processes = load_processes_from_csv(csv_path)

    assert processes == (
        Process("P1", 0, 5),
        Process("P2", 3, 2),
    )


def test_load_processes_missing_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        load_processes_from_csv(tmp_path / "does_not_exist.csv")


def test_load_processes_missing_required_column(tmp_path: Path):
    csv_path = tmp_path / "missing_col.csv"
    csv_path.write_text("pid,arrival_time\nP1,0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="burst_time"):
        load_processes_from_csv(csv_path)


def test_load_processes_empty_or_header_only_raises(tmp_path: Path):
    empty_path = tmp_path / "empty.csv"
    empty_path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        load_processes_from_csv(empty_path)

    header_only_path = tmp_path / "header_only.csv"
    header_only_path.write_text("pid,arrival_time,burst_time\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no process rows"):
        load_processes_from_csv(header_only_path)


@pytest.mark.parametrize(
    ("content", "match"),
    [
        ("pid,arrival_time,burst_time\n,0,3\n", "Process ID"),
        ("pid,arrival_time,burst_time\nP1,abc,3\n", "arrival_time"),
        ("pid,arrival_time,burst_time\nP1,0,1.5\n", "burst_time"),
        ("pid,arrival_time,burst_time\nP1,-1,3\n", "negative"),
        ("pid,arrival_time,burst_time\nP1,0,0\n", "greater than zero"),
        ("pid,arrival_time,burst_time\nP1,0,\n", "missing value"),
        ("pid,arrival_time,burst_time\nP1,0,3,extra\n", "extra columns"),
        ("pid,arrival_time,burst_time\nP1,0,3\nP1,2,4\n", "Duplicate process ID"),
    ],
)
def test_load_processes_rejects_invalid_rows(
    tmp_path: Path, content: str, match: str
):
    csv_path = tmp_path / "invalid.csv"
    csv_path.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match=match):
        load_processes_from_csv(csv_path)


def test_save_and_reload_processes_round_trip(tmp_path: Path):
    original = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
    ]
    output_path = tmp_path / "nested" / "saved.csv"

    saved_path = save_processes_to_csv(original, output_path)

    assert saved_path == output_path
    assert load_processes_from_csv(output_path) == tuple(original)


def test_export_result_to_csv(tmp_path: Path):
    processes = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    ]
    result = fcfs_schedule(processes)
    output_path = tmp_path / "out" / "fcfs_result.csv"

    exported_path = export_result_to_csv(result, output_path)

    assert exported_path == output_path
    with output_path.open(mode="r", encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    assert rows[0] == list(RESULT_CSV_HEADERS)
    assert len(rows) == 5
    assert rows[1] == ["P1", "0", "7", "0", "7", "0", "7", "0"]
    assert rows[4] == ["P4", "5", "3", "12", "15", "7", "10", "7"]


def test_export_result_to_csv_with_summary(tmp_path: Path):
    processes = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    ]
    result = fcfs_schedule(processes)
    output_path = tmp_path / "fcfs_summary.csv"

    export_result_to_csv(result, output_path, include_summary=True)

    with output_path.open(mode="r", encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    assert rows[-1] == ["AVERAGE", "", "", "", "", "4.75", "8.50", "4.75"]


def test_export_sjf_result_to_csv(tmp_path: Path):
    processes = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    ]
    result = sjf_non_preemptive_schedule(processes)
    output_path = tmp_path / "out" / "sjf_result.csv"

    exported_path = export_result_to_csv(result, output_path)

    assert exported_path == output_path
    with output_path.open(mode="r", encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    assert rows[0] == list(RESULT_CSV_HEADERS)
    assert len(rows) == 5
    assert rows[1] == ["P1", "0", "7", "0", "7", "0", "7", "0"]
    assert rows[2] == ["P2", "2", "4", "11", "15", "9", "13", "9"]
    assert rows[3] == ["P3", "4", "1", "7", "8", "3", "4", "3"]
    assert rows[4] == ["P4", "5", "3", "8", "11", "3", "6", "3"]


def test_export_sjf_result_to_csv_with_summary(tmp_path: Path):
    processes = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    ]
    result = sjf_non_preemptive_schedule(processes)
    output_path = tmp_path / "sjf_summary.csv"

    export_result_to_csv(result, output_path, include_summary=True)

    with output_path.open(mode="r", encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))

    assert rows[-1] == ["AVERAGE", "", "", "", "", "3.75", "7.50", "3.75"]


def test_export_result_rejects_invalid_type(tmp_path: Path):
    with pytest.raises(TypeError, match="SchedulingResult"):
        export_result_to_csv("not-a-result", tmp_path / "bad.csv")  # type: ignore[arg-type]