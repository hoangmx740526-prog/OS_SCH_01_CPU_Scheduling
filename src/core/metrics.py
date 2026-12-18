from collections.abc import Sequence

from src.core.process import (
    Process,
    ProcessMetrics,
    ScheduleSegment,
    SchedulingResult,
    validate_processes,
)


def build_result(
    algorithm: str,
    processes: Sequence[Process],
    segments: Sequence[ScheduleSegment],
) -> SchedulingResult:
    """Build a scheduling result and calculate process metrics."""

    if not isinstance(algorithm, str) or not algorithm.strip():
        raise ValueError("Algorithm name must not be empty.")

    items = validate_processes(processes)
    schedule = tuple(segments)

    execution: dict[str, ScheduleSegment] = {}
    previous_end = 0

    for segment in schedule:
        if not isinstance(segment, ScheduleSegment):
            raise TypeError("Every segment must be a ScheduleSegment.")

        if segment.start_time < previous_end:
            raise ValueError("Schedule segments must not overlap or be out of order.")

        previous_end = segment.end_time

        if segment.pid is None:
            continue

        if segment.pid in execution:
            raise ValueError(f"Process scheduled more than once: {segment.pid}")

        execution[segment.pid] = segment

    expected_pids = {process.pid for process in items}

    if set(execution) != expected_pids:
        raise ValueError("Every process must appear exactly once in the schedule.")

    results: list[ProcessMetrics] = []

    for process in items:
        segment = execution[process.pid]

        if segment.start_time < process.arrival_time:
            raise ValueError(f"{process.pid} starts before its arrival time.")

        completion_time = segment.end_time
        turnaround_time = completion_time - process.arrival_time
        waiting_time = turnaround_time - process.burst_time
        response_time = segment.start_time - process.arrival_time

        results.append(
            ProcessMetrics(
                pid=process.pid,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
                start_time=segment.start_time,
                completion_time=completion_time,
                waiting_time=waiting_time,
                turnaround_time=turnaround_time,
                response_time=response_time,
            )
        )

    return SchedulingResult(
        algorithm=algorithm,
        segments=schedule,
        metrics=tuple(results),
    )
