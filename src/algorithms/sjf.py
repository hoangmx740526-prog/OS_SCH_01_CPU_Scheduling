from collections.abc import Sequence

from src.core.metrics import build_result
from src.core.process import (
    Process,
    ScheduleSegment,
    SchedulingResult,
    validate_processes,
)


def sjf_non_preemptive_schedule(
    processes: Sequence[Process],
) -> SchedulingResult:
    """
    Simulate Shortest Job First Non-preemptive scheduling.

    Tie-breaking:
    1. Shorter burst time.
    2. Earlier arrival time.
    3. Original input order.
    """

    items = validate_processes(processes)

    pending = list(enumerate(items))
    segments: list[ScheduleSegment] = []
    current_time = 0

    while pending:
        ready = [
            item
            for item in pending
            if item[1].arrival_time <= current_time
        ]

        if not ready:
            next_arrival = min(
                process.arrival_time
                for _, process in pending
            )

            segments.append(
                ScheduleSegment(
                    pid=None,
                    start_time=current_time,
                    end_time=next_arrival,
                )
            )

            current_time = next_arrival

            ready = [
                item
                for item in pending
                if item[1].arrival_time <= current_time
            ]

        selected_index, selected_process = min(
            ready,
            key=lambda item: (
                item[1].burst_time,
                item[1].arrival_time,
                item[0],
            ),
        )

        start_time = current_time
        completion_time = start_time + selected_process.burst_time

        segments.append(
            ScheduleSegment(
                pid=selected_process.pid,
                start_time=start_time,
                end_time=completion_time,
            )
        )

        current_time = completion_time

        pending = [
            item
            for item in pending
            if item[0] != selected_index
        ]

    return build_result("SJF Non-preemptive", items, segments)
