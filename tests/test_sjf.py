from src.algorithms.sjf import sjf_non_preemptive_schedule
from src.core.process import Process


def test_sjf_sample_data():
    processes = [
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    ]

    result = sjf_non_preemptive_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        ("P1", 0, 7),
        ("P3", 7, 8),
        ("P4", 8, 11),
        ("P2", 11, 15),
    ]

    assert result.average_waiting_time == 3.75
    assert result.average_turnaround_time == 7.5
    assert result.average_response_time == 3.75


def test_sjf_tie_breaking_uses_arrival_then_input_order():
    processes = [
        Process("P1", 0, 1),
        Process("P2", 0, 3),
        Process("P3", 1, 3),
    ]

    result = sjf_non_preemptive_schedule(processes)

    scheduled_pids = [
        segment.pid
        for segment in result.segments
        if segment.pid is not None
    ]

    assert scheduled_pids == ["P1", "P2", "P3"]


def test_sjf_handles_cpu_idle_time():
    processes = [
        Process("P1", 3, 2),
    ]

    result = sjf_non_preemptive_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        (None, 0, 3),
        ("P1", 3, 5),
    ]


def test_sjf_unsorted_arrivals_and_multiple_idle_gaps():
    processes = [
        Process("P2", 6, 2),
        Process("P1", 2, 3),
        Process("P3", 6, 1),
    ]

    result = sjf_non_preemptive_schedule(processes)

    assert [
        (segment.pid, segment.start_time, segment.end_time)
        for segment in result.segments
    ] == [
        (None, 0, 2),
        ("P1", 2, 5),
        (None, 5, 6),
        ("P3", 6, 7),
        ("P2", 7, 9),
    ]


def test_sjf_same_arrival_and_burst_preserves_input_order():
    processes = [
        Process("P1", 0, 2),
        Process("P2", 2, 4),
        Process("P3", 2, 4),
    ]

    result = sjf_non_preemptive_schedule(processes)

    scheduled_pids = [
        segment.pid
        for segment in result.segments
        if segment.pid is not None
    ]

    assert scheduled_pids == ["P1", "P2", "P3"]
