# OS_SCH_01 – CPU Scheduling Simulator



A Python desktop application for simulating and comparing two non-preemptive CPU scheduling algorithms: First-Come, First-Served (FCFS) and Shortest Job First (SJF).



The application provides a graphical user interface, Gantt chart visualization, scheduling metrics, CSV import/export, automated testing, and performance benchmarking.



## 1. Features



- Simulate FCFS CPU scheduling.

- Simulate SJF Non-preemptive CPU scheduling.

- Add, edit, and remove processes.

- Import process data from CSV files.

- Save process input data to CSV.

- Export scheduling results to CSV.

- Visualize CPU execution using a Gantt chart.

- Display CPU IDLE intervals.

- Calculate waiting, turnaround, and response times.

- Display average scheduling metrics.

- Validate invalid inputs and duplicate process IDs.

- Run automated unit and GUI tests.

- Benchmark FCFS and SJF execution performance.



## 2. Scheduling Algorithms



### 2.1 First-Come, First-Served (FCFS)



FCFS executes processes in ascending order of arrival time.



Tie-breaking rules:



1. Earlier arrival time.

2. Original input order when arrival times are equal.



FCFS is non-preemptive. Once a process starts execution, it continues until completion.



### 2.2 Shortest Job First (SJF) Non-preemptive



SJF selects the process with the shortest burst time among processes that have arrived and are waiting in the ready queue.



Tie-breaking rules:



1. Shorter burst time.

2. Earlier arrival time.

3. Original input order.



The implementation uses a min-heap to manage the ready queue.



## 3. Scheduling Metrics



For each process, the application calculates:



| Metric | Formula |

|---|---|

| Turnaround Time | Completion Time - Arrival Time |

| Waiting Time | Turnaround Time - Burst Time |

| Response Time | Start Time - Arrival Time |



The application also calculates:



- Average Waiting Time.

- Average Turnaround Time.

- Average Response Time.



Scheduling metrics use simulation time units, not milliseconds.



## 4. Technologies



| Technology | Version / Usage |

|---|---|

| Python | 3.15.2 (tested development environment) |

| PySide6 | 6.12.1 |

| pytest | 9.2.0 |

| CSV | Input/output data handling |

| heapq | SJF ready queue |

| perf_counter_ns | Benchmark timing |



## 5. Project Structure



    OS_SCH_01_CPU_Scheduling/

    |

    ├── benchmarks/

    │   ├── __init__.py

    │   └── benchmark_scheduling.py

    |

    ├── docs/

    |

    ├── input/

    │   └── sample_processes.csv

    |

    ├── output/

    │   ├── .gitkeep

    │   └── benchmark_results.csv

    |

    ├── report/

    |

    ├── src/

    │   ├── algorithms/

    │   │   ├── fcfs.py

    │   │   └── sjf.py

    │   │

    │   ├── core/

    │   │   ├── metrics.py

    │   │   └── process.py

    │   │

    │   ├── gui/

    │   │   ├── gantt_chart.py

    │   │   └── main_window.py

    │   │

    │   ├── utils/

    │   │   └── csv_handler.py

    │   │

    │   └── main.py

    |

    ├── tests/

    │   ├── test_benchmark.py

    │   ├── test_csv_handler.py

    │   ├── test_fcfs.py

    │   ├── test_gui.py

    │   └── test_sjf.py

    |

    ├── requirements.txt

    └── README.md



## 6. Installation



### Requirements



- Windows 10 or Windows 11.

- Python 3.15 for the commands shown below.

- Git.



### Clone the repository



```powershell

git clone https://github.com/hoangmx740526-prog/OS_SCH_01_CPU_Scheduling.git



cd OS_SCH_01_CPU_Scheduling
```

### Create a virtual environment

```powershell
py -3.15 -m venv .venv
```

The following commands use the virtual environment's Python executable directly. Activating the environment is not required.

### Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

## 7. Run the Desktop Application

Run the following command from the project root directory:

```powershell
.\.venv\Scripts\python.exe -m src.main
```

The application opens the CPU Scheduling Simulator window.

Select an algorithm, manage process input data, and click **Run Scheduling** to display the Gantt chart and scheduling metrics.

## 8. CSV Input Format

The input CSV file must contain these columns:

```csv
pid,arrival_time,burst_time
P1,0,7
P2,2,4
P3,4,1
P4,5,3
```

- `pid`: Unique process identifier.
- `arrival_time`: Process arrival time, greater than or equal to zero.
- `burst_time`: CPU execution duration, greater than zero.

The application validates process data before scheduling.

## 9. Run Automated Tests

Run the complete test suite from the project root:

```powershell
$runId = Get-Date -Format "yyyyMMdd_HHmmss_fff"
$baseTemp = Join-Path (Resolve-Path ".\.venv").Path "pytest-$runId"

.\.venv\Scripts\python.exe -m pytest -v --basetemp $baseTemp
```

The test suite covers:

- FCFS scheduling.
- SJF Non-preemptive scheduling.
- CSV import and export.
- GUI interactions and input validation.
- Gantt chart rendering.
- Benchmark data generation and CSV export.

Latest verified test results:

| Test Group | Passed |
|---|---:|
| CSV Handler | 19 |
| FCFS | 5 |
| SJF | 5 |
| GUI | 15 |
| Benchmark | 4 |
| **Total** | **48** |

All 48 tests passed in the latest recorded verification run.

GUI tests use the Qt offscreen platform, so a physical display is not required for automated GUI testing.

## 10. Performance Benchmark

The project includes a benchmark tool for comparing FCFS and SJF Non-preemptive.

Run the benchmark:

```powershell
.\.venv\Scripts\python.exe -m benchmarks.benchmark_scheduling `
    --sizes 100,500,1000,2500,5000 `
    --repetitions 7 `
    --warmups 2 `
    --seed 2026 `
    --output .\output\benchmark_results.csv
```

The benchmark measures:

- Median execution time.
- Mean execution time.
- Minimum execution time.
- Maximum execution time.
- Average waiting time.
- Average turnaround time.
- Average response time.

### Benchmark Methodology

- Both algorithms use the same generated workload for each process count.
- Workloads are generated using deterministic random seeds.
- Warm-up iterations are excluded from measurements.
- Execution order alternates between algorithms to reduce order-related timing bias.
- `perf_counter_ns()` is used to measure execution time.
- Workload generation and CSV writing are excluded from the measured interval.
- The measured interval includes input validation, scheduling, and metric construction.

### Recorded Benchmark Results

The following values are from the committed benchmark dataset:

| Processes | FCFS Median (ms) | SJF Median (ms) |
|---:|---:|---:|
| 100 | 0.1513 | 0.1872 |
| 500 | 0.7910 | 0.9972 |
| 1,000 | 1.5983 | 2.0786 |
| 2,500 | 4.2491 | 5.6852 |
| 5,000 | 10.3030 | 13.1922 |

In this recorded experiment, FCFS has a lower execution time, while SJF achieves a lower average waiting time.

Execution times depend on the computer and system load. Results may vary between benchmark runs.

Benchmark results are saved to:

`output/benchmark_results.csv`

## 11. Repository

GitHub repository:

https://github.com/hoangmx740526-prog/OS_SCH_01_CPU_Scheduling

---

OS_SCH_01 – FCFS and SJF Non-preemptive CPU Scheduling Simulator