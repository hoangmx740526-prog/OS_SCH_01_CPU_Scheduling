from collections.abc import Sequence

from src.core.metrics import build_result
from src.core.process import (
    Process,
    ScheduleSegment,
    SchedulingResult,
    validate_processes,
)


def fcfs_schedule(processes: Sequence[Process]) -> SchedulingResult:
    """Simulate non-preemptive First-Come, First-Served (FCFS) CPU scheduling.

    Tie-breaking rules:
        1. Earlier arrival time (`arrival_time`).
        2. Original input order (preserved by Python's stable sort).

    Args:
        processes: Sequence of `Process` objects to be scheduled.

    Returns:
        A `SchedulingResult` containing Gantt chart segments and computed
        scheduling metrics for FCFS.

    Raises:
        ValueError: If `processes` is empty or contains invalid process data.
    """
    items = validate_processes(processes)

    # Python's sorted() is guaranteed to be stable, preserving input order on ties.
    ordered_processes = sorted(items, key=lambda process: process.arrival_time)

    segments: list[ScheduleSegment] = []
    current_time = 0

    for process in ordered_processes:
        if current_time < process.arrival_time:
            segments.append(
                ScheduleSegment(
                    pid=None,
                    start_time=current_time,
                    end_time=process.arrival_time,
                )
            )
            current_time = process.arrival_time

        start_time = current_time
        completion_time = start_time + process.burst_time

        segments.append(
            ScheduleSegment(
                pid=process.pid,
                start_time=start_time,
                end_time=completion_time,
            )
        )
        current_time = completion_time

    return build_result("FCFS", items, segments)