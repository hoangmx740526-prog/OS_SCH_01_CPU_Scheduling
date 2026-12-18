from src.algorithms.fcfs import fcfs_schedule
from src.core.process import Process


def test_fcfs_sample_data():
    processes = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    ]

    result = fcfs_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        ("P1", 0, 7),
        ("P2", 7, 11),
        ("P3", 11, 12),
        ("P4", 12, 15),
    ]

    assert result.average_waiting_time == 4.75
    assert result.average_turnaround_time == 8.5
    assert result.average_response_time == 4.75


def test_fcfs_handles_cpu_idle_time():
    processes = [
        Process("P1", 2, 3),
        Process("P2", 8, 1),
    ]

    result = fcfs_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        (None, 0, 2),
        ("P1", 2, 5),
        (None, 5, 8),
        ("P2", 8, 9),
    ]
