# Software Requirements

## 1. Project Overview

OS_SCH_01 is a Python desktop application that simulates and compares two non-preemptive CPU scheduling algorithms: First-Come, First-Served (FCFS) and Shortest Job First (SJF).

The application is designed for learning and demonstrating operating system CPU scheduling concepts.

## 2. Functional Requirements

### FR-01: Process Management
- Add a process with a process ID, arrival time, and burst time.
- Edit an existing process.
- Remove a selected process.
- Display the process list in the graphical interface.

### FR-02: Input Validation
- Process IDs must not be empty.
- Process IDs must be unique.
- Arrival time must be a non-negative integer.
- Burst time must be a positive integer.
- Invalid input must be rejected with an appropriate warning or error.

### FR-03: FCFS Scheduling
- Schedule processes in ascending order of arrival time.
- Preserve original input order when arrival times are equal.
- Execute each process to completion without preemption.

### FR-04: SJF Non-preemptive Scheduling
- Select the available process with the shortest burst time.
- Use arrival time as a tie-breaker.
- Preserve original input order when arrival time and burst time are equal.
- Execute each selected process to completion without preemption.

### FR-05: Gantt Chart
- Display the execution order of scheduled processes.
- Display execution time boundaries.
- Represent CPU idle intervals when no process is ready.

### FR-06: Scheduling Metrics
For each process, calculate:
- Completion Time.
- Turnaround Time.
- Waiting Time.
- Response Time.

Calculate and display average waiting time, average turnaround time, and average response time.

### FR-07: CSV Input and Output
- Import process data from CSV.
- Save process input data to CSV.
- Export scheduling results to CSV.
- Reject invalid CSV data and report the encountered errors.

### FR-08: Performance Benchmark
- Compare FCFS and SJF execution performance.
- Use identical generated workloads for both algorithms at each process count.
- Record timing measurements and scheduling metrics.
- Save benchmark results in CSV format.

## 3. Data Requirements

Each input process contains:

| Field | Description |
|---|---|
| pid | Unique process identifier |
| arrival_time | Time when the process arrives |
| burst_time | CPU execution duration |

Arrival time must be non-negative. Burst time must be greater than zero.

## 4. Non-functional Requirements

### NFR-01: Usability
The application provides a desktop graphical user interface for process management and scheduling simulation.

### NFR-02: Correctness
Scheduling results and calculated metrics must follow the definitions of the selected algorithms.

### NFR-03: Reliability
Invalid process data and invalid CSV input must be handled without silently producing incorrect scheduling results.

### NFR-04: Maintainability
The project separates scheduling algorithms, core data structures, GUI components, CSV utilities, tests, and benchmarks.

### NFR-05: Testability
The project provides automated tests for scheduling algorithms, CSV handling, GUI behavior, and benchmarking.

## 5. Scope

The project focuses on FCFS and non-preemptive SJF scheduling.

Preemptive scheduling algorithms such as Round Robin and Shortest Remaining Time First are outside the current project scope.
