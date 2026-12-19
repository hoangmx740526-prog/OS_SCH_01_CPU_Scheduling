import csv
from collections.abc import Iterable
from pathlib import Path

from src.core.process import Process, SchedulingResult, validate_processes

PROCESS_CSV_HEADERS = ("pid", "arrival_time", "burst_time")
RESULT_CSV_HEADERS = (
    "pid",
    "arrival_time",
    "burst_time",
    "start_time",
    "completion_time",
    "waiting_time",
    "turnaround_time",
    "response_time",
)


def _parse_int(value: str | None, field_name: str, row_number: int) -> int:
    """Parse a required integer field from a CSV row."""

    if value is None or not value.strip():
        raise ValueError(f"Row {row_number}: missing value for '{field_name}'.")

    raw = value.strip()
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(
            f"Row {row_number}: '{field_name}' must be an integer, got '{raw}'."
        ) from exc


def load_processes_from_csv(file_path: str | Path) -> tuple[Process, ...]:
    """Load and validate CPU processes from a CSV file."""

    path = Path(file_path)

    with path.open(mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing a header row.")

        headers = [name.strip() if name is not None else "" for name in reader.fieldnames]
        non_empty_headers = [name for name in headers if name]
        if len(non_empty_headers) != len(set(non_empty_headers)):
            raise ValueError("CSV file contains duplicate column headers.")

        missing = [column for column in PROCESS_CSV_HEADERS if column not in headers]
        if missing:
            raise ValueError(
                f"Missing required CSV columns: {', '.join(missing)}."
            )

        reader.fieldnames = headers
        processes: list[Process] = []

        for row_number, row in enumerate(reader, start=2):
            extra_values = row.get(None)
            if extra_values and any((cell or "").strip() for cell in extra_values):
                raise ValueError(f"Row {row_number}: unexpected extra columns.")

            values = [row.get(column) for column in PROCESS_CSV_HEADERS]
            if all(value is None or not value.strip() for value in values):
                continue

            pid = (row.get("pid") or "").strip()
            if not pid:
                raise ValueError(f"Row {row_number}: Process ID must not be empty.")

            arrival_time = _parse_int(row.get("arrival_time"), "arrival_time", row_number)
            burst_time = _parse_int(row.get("burst_time"), "burst_time", row_number)

            try:
                processes.append(
                    Process(
                        pid=pid,
                        arrival_time=arrival_time,
                        burst_time=burst_time,
                    )
                )
            except ValueError as exc:
                raise ValueError(f"Row {row_number}: {exc}") from exc

    if not processes:
        raise ValueError("CSV file contains no process rows.")

    return validate_processes(processes)


def save_processes_to_csv(
    processes: Iterable[Process],
    file_path: str | Path,
) -> Path:
    """Save validated CPU processes to a CSV file."""

    items = validate_processes(processes)
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open(mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(PROCESS_CSV_HEADERS)
        for process in items:
            writer.writerow(
                [process.pid, process.arrival_time, process.burst_time]
            )

    return path


def export_result_to_csv(
    result: SchedulingResult,
    file_path: str | Path,
    *,
    include_summary: bool = False,
) -> Path:
    """Export scheduling metrics from a SchedulingResult to a CSV file."""

    if not isinstance(result, SchedulingResult):
        raise TypeError("result must be a SchedulingResult instance.")

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open(mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(RESULT_CSV_HEADERS)

        for metric in result.metrics:
            writer.writerow(
                [
                    metric.pid,
                    metric.arrival_time,
                    metric.burst_time,
                    metric.start_time,
                    metric.completion_time,
                    metric.waiting_time,
                    metric.turnaround_time,
                    metric.response_time,
                ]
            )

        if include_summary:
            writer.writerow(
                [
                    "AVERAGE",
                    "",
                    "",
                    "",
                    "",
                    f"{result.average_waiting_time:.2f}",
                    f"{result.average_turnaround_time:.2f}",
                    f"{result.average_response_time:.2f}",
                ]
            )

    return path