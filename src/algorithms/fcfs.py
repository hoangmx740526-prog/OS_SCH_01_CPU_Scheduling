from collections.abc import Sequence

from src.core.metrics import build_result
from src.core.process import (
    Process,
    ScheduleSegment,
    SchedulingResult,
    validate_processes,
)


def fcfs_schedule(processes: Sequence[Process]) -> SchedulingResult:
    """
    Simulate First Come First Served scheduling.

    Tie-breaking:
    1. Earlier arrival time.
    2. Original input order.
    """

    items = validate_processes(processes)

    ordered = sorted(
        enumerate(items),
        key=lambda item: (item[1].arrival_time, item[0]),
    )

    segments: list[ScheduleSegment] = []
    current_time = 0

    for _, process in ordered:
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
