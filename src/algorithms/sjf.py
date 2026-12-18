from collections.abc import Sequence
import heapq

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
    Simulate Shortest Job First Non-preemptive scheduling using a min-heap.

    Tie-breaking:
    1. Shorter burst time.
    2. Earlier arrival time.
    3. Original input order.
    """
    items = validate_processes(processes)

    indexed_items = sorted(
        enumerate(items),
        key=lambda item: (item[1].arrival_time, item[0]),
    )

    ready_heap: list[tuple[int, int, int, Process]] = []
    segments: list[ScheduleSegment] = []
    current_time = 0
    cursor = 0
    total = len(indexed_items)

    while cursor < total or ready_heap:
        if not ready_heap and indexed_items[cursor][1].arrival_time > current_time:
            next_arrival = indexed_items[cursor][1].arrival_time
            segments.append(
                ScheduleSegment(
                    pid=None,
                    start_time=current_time,
                    end_time=next_arrival,
                )
            )
            current_time = next_arrival

        while cursor < total and indexed_items[cursor][1].arrival_time <= current_time:
            orig_idx, proc = indexed_items[cursor]
            heapq.heappush(
                ready_heap,
                (proc.burst_time, proc.arrival_time, orig_idx, proc),
            )
            cursor += 1

        _, _, _, selected_process = heapq.heappop(ready_heap)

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

    return build_result("SJF Non-preemptive", items, segments)
