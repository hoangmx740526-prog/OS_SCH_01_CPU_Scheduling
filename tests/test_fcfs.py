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


def test_fcfs_unsorted_arrival_times():
    processes = [
        Process("P3", 4, 2),
        Process("P1", 0, 3),
        Process("P2", 2, 1),
    ]

    result = fcfs_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        ("P1", 0, 3),
        ("P2", 3, 4),
        ("P3", 4, 6),
    ]


def test_fcfs_tie_breaking_preserves_input_order():
    processes = [
        Process("P2", 1, 2),
        Process("P1", 1, 4),
        Process("P3", 1, 1),
    ]

    result = fcfs_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        (None, 0, 1),
        ("P2", 1, 3),
        ("P1", 3, 7),
        ("P3", 7, 8),
    ]


def test_fcfs_empty_processes():
    result = fcfs_schedule([])

    assert result.segments == ()
    assert result.average_waiting_time == 0
    assert result.average_turnaround_time == 0
    assert result.average_response_time == 0