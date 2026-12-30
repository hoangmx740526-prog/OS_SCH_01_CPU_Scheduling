# Algorithm Design

## 1. Introduction

OS_SCH_01 is a desktop application that simulates two non-preemptive CPU scheduling algorithms:

- First-Come, First-Served (FCFS).

- Shortest Job First (SJF).

The application schedules processes, displays their execution order using a Gantt Chart, and calculates scheduling metrics.

Each process contains three input attributes:

| Attribute | Description |

|---|---|

| PID | Unique process identifier |

| Arrival Time (AT) | Time when the process arrives |

| Burst Time (BT) | CPU execution time required |

## 2. FCFS Scheduling Algorithm

### 2.1. Operating Principle

FCFS executes processes in ascending order of arrival time.

The process that arrives first receives CPU access first.

When multiple processes have the same arrival time, their original input order is preserved.

FCFS is non-preemptive. Once a process starts execution, it continues until completion.

### 2.2. Algorithm Steps

1\. Receive the input process list.

2\. Preserve the original input order.

3\. Sort processes by arrival time and original input order.

4\. Initialize the CPU clock to zero.

5\. Process each process in the sorted list.

6\. If the CPU clock is earlier than the next arrival time, record an IDLE interval.

7\. Calculate the process start time and completion time.

8\. Update the CPU clock.

9\. Calculate scheduling metrics.

10\. Return the scheduling result.

### 2.3. FCFS Pseudocode

```text

Sort processes by (arrival_time, input_order)

current_time = 0

For each process:

&nbsp;   If current_time < arrival_time:

&nbsp;       Record CPU IDLE interval

&nbsp;   start_time = max(current_time, arrival_time)

&nbsp;   completion_time = start_time + burst_time

&nbsp;   current_time = completion_time

Calculate scheduling metrics

Return schedule

```

### 2.4. FCFS Time Complexity

Sorting the processes requires O(n log n) time.

Processing the sorted list requires O(n) time.

Overall time complexity:

O(n log n)

## 3. SJF Non-preemptive Scheduling Algorithm

### 3.1. Operating Principle

SJF selects the process with the shortest burst time among processes that have already arrived and are waiting in the ready queue.

The selected process executes until completion.

A newly arriving process cannot interrupt the currently running process.

### 3.2. Tie-breaking Rules

When multiple processes are available, the selection order is:

1\. Shorter burst time.

2\. Earlier arrival time.

3\. Original input order.

These rules ensure deterministic scheduling results.

### 3.3. Ready Queue

The implementation uses a min-heap to manage the ready queue.

The process selection key is:

```text

(burst_time, arrival_time, input_order)

```

Only processes whose arrival time is less than or equal to the current CPU time are eligible for selection.

### 3.4. Algorithm Steps

1\. Sort processes by arrival time and original input order.

2\. Initialize an empty min-heap.

3\. Set the CPU clock to zero.

4\. Add all processes that have arrived to the ready queue.

5\. If the ready queue is empty, advance the CPU clock to the next arrival time and record an IDLE interval when necessary.

6\. Otherwise, select the process with the smallest scheduling key.

7\. Set its start time and calculate its completion time.

8\. Update the CPU clock.

9\. Repeat until all processes have completed.

10\. Calculate scheduling metrics.

11\. Return the scheduling result.

### 3.5. SJF Pseudocode

```text

Sort processes by (arrival_time, input_order)

Initialize empty min_heap

current_time = 0

While unfinished processes remain:

&nbsp;   Add all arrived processes to min_heap

&nbsp;   If min_heap is empty:

&nbsp;       Advance current_time to next arrival

&nbsp;       Record IDLE interval

&nbsp;       Continue

&nbsp;   Select process with smallest:

&nbsp;       (burst_time, arrival_time, input_order)

&nbsp;   start_time = current_time

&nbsp;   completion_time = start_time + burst_time

&nbsp;   current_time = completion_time

Calculate scheduling metrics

Return schedule

```

### 3.6. SJF Time Complexity

Sorting the processes requires O(n log n) time.

Each process is inserted into and removed from the min-heap once. Each heap operation requires O(log n) time.

Overall time complexity:

O(n log n)

## 4. CPU Idle Time

CPU IDLE occurs when no process is available for execution.

Example:

- P1 arrives at time 0 and requires 3 time units.

- P2 arrives at time 6 and requires 2 time units.

The resulting Gantt Chart is:

```text

| P1 | IDLE | P2 |

0    3      6    8

```

The idle interval is displayed in the Gantt Chart but is not treated as a process when calculating average process metrics.

## 5. Gantt Chart Design

The Gantt Chart represents the CPU execution timeline.

Each segment contains:

- Process identifier or IDLE label.

- Start time.

- End time.

The graphical interface uses these segments to draw the execution order and time boundaries.

## 6. Scheduling Metrics

The simulator calculates the following metrics for every process:

| Metric | Formula |

|---|---|

| Completion Time (CT) | Process end time |

| Turnaround Time (TAT) | CT - Arrival Time |

| Waiting Time (WT) | Start Time - Arrival Time |

| Response Time (RT) | Start Time - Arrival Time |

For non-preemptive scheduling, each process starts execution only once.

Therefore:

Response Time = Waiting Time

### 6.1. Average Metrics

The application calculates:

```text

Average Waiting Time =

Sum of Waiting Times / Number of Processes

Average Turnaround Time =

Sum of Turnaround Times / Number of Processes

Average Response Time =

Sum of Response Times / Number of Processes

```

## 7. Algorithm Comparison

| Characteristic | FCFS | SJF Non-preemptive |

|---|---|---|

| Selection rule | Earliest arrival | Shortest available burst |

| Preemption | No | No |

| Data structure | Sorted process list | Min-heap |

| Tie-breaking | Arrival time, input order | Burst time, arrival time, input order |

| Time complexity | O(n log n) | O(n log n) |

| Main advantage | Simple and predictable | Can reduce average waiting time |

| Main limitation | Long processes can delay short ones | Long processes may wait longer |

## 8. Scope and Limitations

The current project implements FCFS and non-preemptive SJF only.

The following algorithms are outside the current project scope:

- Round Robin.

- Shortest Remaining Time First.

- Preemptive Priority Scheduling.

Benchmark execution times depend on computer hardware and system load. Recorded benchmark values are experimental measurements and are not universal performance guarantees.
