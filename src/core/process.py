from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Process:
    """Represents a CPU process."""

    pid: str
    arrival_time: int
    burst_time: int

    def __post_init__(self) -> None:
        if not isinstance(self.pid, str) or not self.pid.strip():
            raise ValueError("Process ID must not be empty.")

        if isinstance(self.arrival_time, bool) or not isinstance(self.arrival_time, int):
            raise ValueError("Arrival time must be an integer.")

        if isinstance(self.burst_time, bool) or not isinstance(self.burst_time, int):
            raise ValueError("Burst time must be an integer.")

        if self.arrival_time < 0:
            raise ValueError("Arrival time cannot be negative.")

        if self.burst_time <= 0:
            raise ValueError("Burst time must be greater than zero.")


@dataclass(frozen=True, slots=True)
class ScheduleSegment:
    """Represents one interval on the Gantt chart."""

    pid: str | None
    start_time: int
    end_time: int

    def __post_init__(self) -> None:
        if self.pid is not None and (
            not isinstance(self.pid, str) or not self.pid.strip()
        ):
            raise ValueError("Segment PID must be a non-empty string or None.")

        if self.start_time < 0:
            raise ValueError("Segment start time cannot be negative.")

        if self.end_time <= self.start_time:
            raise ValueError("Segment end time must be greater than start time.")

    @property
    def label(self) -> str:
        return self.pid if self.pid is not None else "IDLE"


@dataclass(frozen=True, slots=True)
class ProcessMetrics:
    """Stores calculated scheduling metrics for one process."""

    pid: str
    arrival_time: int
    burst_time: int
    start_time: int
    completion_time: int
    waiting_time: int
    turnaround_time: int
    response_time: int


@dataclass(frozen=True, slots=True)
class SchedulingResult:
    """Stores the complete result of a scheduling algorithm."""

    algorithm: str
    segments: tuple[ScheduleSegment, ...]
    metrics: tuple[ProcessMetrics, ...]

    @property
    def average_waiting_time(self) -> float:
        if not self.metrics:
            return 0.0
        return sum(m.waiting_time for m in self.metrics) / len(self.metrics)

    @property
    def average_turnaround_time(self) -> float:
        if not self.metrics:
            return 0.0
        return sum(m.turnaround_time for m in self.metrics) / len(self.metrics)

    @property
    def average_response_time(self) -> float:
        if not self.metrics:
            return 0.0
        return sum(m.response_time for m in self.metrics) / len(self.metrics)


def validate_processes(processes: Iterable[Process]) -> tuple[Process, ...]:
    """Validate a collection of processes and ensure unique PIDs."""

    items = tuple(processes)

    seen: set[str] = set()

    for process in items:
        if not isinstance(process, Process):
            raise TypeError("Every item must be a Process instance.")

        if process.pid in seen:
            raise ValueError(f"Duplicate process ID: {process.pid}")

        seen.add(process.pid)

    return items
