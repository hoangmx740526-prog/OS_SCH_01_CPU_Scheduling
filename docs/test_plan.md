# Test Plan

## 1. Introduction

This document describes the testing strategy for OS_SCH_01 – CPU Scheduling Simulator.

The project implements two non-preemptive CPU scheduling algorithms:

- First-Come, First-Served (FCFS).

- Shortest Job First (SJF).

Testing focuses on scheduling correctness, process validation, CSV input/output, GUI behavior, and benchmark functionality.

## 2. Testing Objectives

The main testing objectives are:

- Verify FCFS scheduling order and execution times.

- Verify SJF process selection and tie-breaking rules.

- Verify waiting, turnaround, and response time calculations.

- Verify CPU IDLE interval handling.

- Verify process input validation.

- Verify CSV import and export functionality.

- Verify GUI operations and Gantt Chart behavior.

- Verify benchmark execution and CSV result generation.

- Detect errors before the final project demonstration.

## 3. Testing Environment

The following environment was used for the recorded automated test execution.

| Component | Version / Configuration |

|---|---|

| Operating System | Windows |

| Python | 3.15.2 |

| pytest | 9.2.0 |

| PySide6 | 6.12.1 |

| Test framework | pytest |

| GUI test platform | Qt offscreen testing |

## 4. Testing Scope

### 4.1. Unit Testing

Unit testing verifies individual scheduling algorithms and supporting functions.

The following modules are covered:

- FCFS scheduling.

- SJF scheduling.

- Scheduling metrics.

- CSV handling.

- Benchmark process generation and execution.

### 4.2. GUI Testing

GUI testing verifies:

- Main window initialization.

- Adding processes.

- Editing processes.

- Removing selected processes.

- Running FCFS from the GUI.

- Running SJF from the GUI.

- Displaying CPU IDLE segments.

- Displaying invalid input warnings.

- Handling duplicate process IDs.

- Importing valid and invalid CSV files.

- Saving input CSV files.

- Exporting scheduling results.

- Handling export requests without an existing result.

- Rendering Gantt Chart segments.

### 4.3. Integration Testing

Integration testing checks interactions between the major components:

- GUI and scheduling algorithms.

- GUI and CSV handler.

- Scheduling algorithms and metrics.

- Benchmark functions and CSV output.

### 4.4. Performance Testing

Performance testing compares FCFS and SJF using generated workloads.

The tested process counts are:

- 100 processes.

- 500 processes.

- 1,000 processes.

- 2,500 processes.

- 5,000 processes.

The benchmark uses one warm-up iteration and seven measured repetitions.

Execution time is measured using `perf_counter_ns()`.

## 5. Test Cases

### 5.1. Benchmark Tests

| Test ID | Test Description | Expected Result |

|---|---|---|

| BEN-01 | Generate processes using a fixed random seed | Identical workloads are generated |

| BEN-02 | Generate processes with invalid counts | Invalid counts are rejected |

| BEN-03 | Run FCFS and SJF benchmarks | Results for both algorithms are returned |

| BEN-04 | Save benchmark results | CSV output is generated |

### 5.2. CSV Handler Tests

| Test ID | Test Description | Expected Result |

|---|---|---|

| CSV-01 | Load sample process CSV | Process records are loaded |

| CSV-02 | Load CSV containing BOM, whitespace, and blank lines | Valid records are handled correctly |

| CSV-03 | Load a missing file | Appropriate error is raised |

| CSV-04 | Load CSV with missing required columns | Input is rejected |

| CSV-05 | Load empty or header-only CSV | Input is rejected |

| CSV-06 | Load CSV with missing process ID | Invalid row is rejected |

| CSV-07 | Load CSV with non-numeric arrival time | Invalid row is rejected |

| CSV-08 | Load CSV with non-integer burst time | Invalid row is rejected |

| CSV-09 | Load CSV with negative arrival time | Invalid row is rejected |

| CSV-10 | Load CSV with zero burst time | Invalid row is rejected |

| CSV-11 | Load CSV with missing values | Invalid row is rejected |

| CSV-12 | Load CSV with extra columns | Invalid row is rejected |

| CSV-13 | Load CSV with duplicate process IDs | Duplicate records are rejected |

| CSV-14 | Save and reload process data | Original process data is preserved |

| CSV-15 | Export FCFS scheduling result | Result CSV is generated |

| CSV-16 | Export FCFS result with summary | Result and summary are generated |

| CSV-17 | Export SJF scheduling result | Result CSV is generated |

| CSV-18 | Export SJF result with summary | Result and summary are generated |

| CSV-19 | Export an invalid result type | Invalid input is rejected |

### 5.3. FCFS Tests

| Test ID | Test Description | Expected Result |

|---|---|---|

| FCFS-01 | Run FCFS with sample data | Correct scheduling result |

| FCFS-02 | Run FCFS with CPU idle time | IDLE interval is recorded |

| FCFS-03 | Run FCFS with unsorted arrival times | Processes are correctly ordered |

| FCFS-04 | Run FCFS with equal arrival times | Original input order is preserved |

| FCFS-05 | Run FCFS with an empty process list | Empty result is handled correctly |

### 5.4. SJF Tests

| Test ID | Test Description | Expected Result |

|---|---|---|

| SJF-01 | Run SJF with sample data | Correct scheduling result |

| SJF-02 | Test burst-time and arrival-time tie-breaking | Correct selection order |

| SJF-03 | Run SJF with CPU idle time | IDLE interval is recorded |

| SJF-04 | Run SJF with unsorted arrivals and multiple idle gaps | Correct scheduling and idle intervals |

| SJF-05 | Run SJF with equal arrival and burst times | Original input order is preserved |

### 5.5. GUI Tests

The GUI automated test suite contains 15 test cases.

| Test ID | Test Description |

|---|---|

| GUI-01 | Main window initialization |

| GUI-02 | Add process |

| GUI-03 | Edit process |

| GUI-04 | Remove selected process |

| GUI-05 | FCFS scheduling from GUI |

| GUI-06 | SJF scheduling from GUI |

| GUI-07 | Display CPU IDLE segments |

| GUI-08 | Invalid burst-time warning |

| GUI-09 | Duplicate process ID warning |

| GUI-10 | Import valid CSV |

| GUI-11 | Import invalid CSV |

| GUI-12 | Save input CSV |

| GUI-13 | Export result CSV |

| GUI-14 | Export without an existing result |

| GUI-15 | Store, clear, and render Gantt Chart segments |

## 6. Automated Test Execution

Run the complete test suite from the project root directory.

```powershell

.\\.venv\\Scripts\\python.exe -m pytest .\\tests -v --basetemp ".\\.venv\\pytest-final"

```

The recorded test execution produced:

```text

collected 48 items

48 passed in 0.45s

```

All 48 automated tests passed in the recorded execution.

## 7. Benchmark Execution

Run the benchmark using:

```powershell

.\\.venv\\Scripts\\python.exe -m benchmarks.benchmark_scheduling

```

The benchmark compares FCFS and SJF using five workload sizes.

The recorded benchmark execution completed successfully and printed:

- Median execution time.

- Mean execution time.

- Average waiting time.

- Average turnaround time.

- Average response time.

The benchmark results are saved to:

`output/benchmark_results.csv`

Performance results may vary depending on computer hardware and system load.

## 8. Manual Acceptance Testing

The following checks are intended for final manual verification.

| Test ID | Manual Verification | Status |

|---|---|---|

| MAN-01 | Launch the desktop application | Pending confirmation |

| MAN-02 | Add, edit, and remove processes | Pending confirmation |

| MAN-03 | Run FCFS using the graphical interface | Pending confirmation |

| MAN-04 | Run SJF using the graphical interface | Pending confirmation |

| MAN-05 | Verify Gantt Chart visualization | Pending confirmation |

| MAN-06 | Verify displayed scheduling metrics | Pending confirmation |

| MAN-07 | Import a sample CSV file | Pending confirmation |

| MAN-08 | Export scheduling results to CSV | Pending confirmation |

| MAN-09 | Verify invalid input handling | Pending confirmation |

These manual checks must only be marked as passed after the corresponding operations have been performed and verified.

## 9. Test Results Summary

The recorded automated test execution produced the following results:

| Test Category | Number of Tests | Result |

|---|---:|---|

| Benchmark | 4 | 4 Passed |

| CSV Handler | 19 | 19 Passed |

| FCFS | 5 | 5 Passed |

| GUI | 15 | 15 Passed |

| SJF | 5 | 5 Passed |

| Total | 48 | 48 Passed |

Overall automated test result:

**48 Passed, 0 Failed.**

The manual acceptance tests remain subject to final verification.

## 10. Conclusion

The recorded automated test execution confirms that all 48 tests passed.

The tests cover scheduling algorithms, CSV handling, GUI behavior, and benchmark functionality.

Manual acceptance testing is documented separately to distinguish automated test evidence from operations that still require direct verification through the desktop application.

The test plan provides a foundation for final project validation and demonstration.
