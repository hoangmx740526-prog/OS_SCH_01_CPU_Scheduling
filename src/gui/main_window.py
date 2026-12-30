from pathlib import Path

from PySide6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.algorithms.fcfs import fcfs_schedule
from src.algorithms.sjf import sjf_non_preemptive_schedule
from src.core.process import (
    Process,
    SchedulingResult,
    validate_processes,
)
from src.gui.gantt_chart import GanttChartWidget
from src.utils.csv_handler import (
    export_result_to_csv,
    load_processes_from_csv,
    save_processes_to_csv,
)


class MainWindow(QMainWindow):
    """Main window of the CPU Scheduling Simulator."""

    def __init__(self):
        super().__init__()

        self.current_result: SchedulingResult | None = None

        self.setWindowTitle("OS_SCH_01 - CPU Scheduling Simulator")
        self.resize(1250, 900)
        self.setMinimumSize(950, 700)

        self._build_interface()
        self._load_initial_data()

    def _build_interface(self):
        content = QWidget()
        root = QVBoxLayout(content)
        root.setContentsMargins(24, 20, 24, 24)
        root.setSpacing(16)

        # Header
        title = QLabel("CPU Scheduling Simulator")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "OS_SCH_01 | FCFS and SJF Non-preemptive Scheduling"
        )
        subtitle.setObjectName("subtitle")

        root.addWidget(title)
        root.addWidget(subtitle)

        # Process Management
        process_group = QGroupBox("Process Management")
        process_layout = QVBoxLayout(process_group)

        self.process_table = QTableWidget(0, 3)
        self.process_table.setHorizontalHeaderLabels(
            ["Process ID", "Arrival Time", "Burst Time"]
        )
        self.process_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.process_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.process_table.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )
        self.process_table.setMinimumHeight(180)

        process_buttons = QHBoxLayout()

        add_button = QPushButton("Add Process")
        add_button.clicked.connect(self._add_process)

        remove_button = QPushButton("Remove Selected")
        remove_button.clicked.connect(self._remove_selected)

        import_button = QPushButton("Import CSV")
        import_button.clicked.connect(self._import_csv)

        save_input_button = QPushButton("Save Input CSV")
        save_input_button.clicked.connect(self._save_input_csv)

        process_buttons.addWidget(add_button)
        process_buttons.addWidget(remove_button)
        process_buttons.addStretch()
        process_buttons.addWidget(import_button)
        process_buttons.addWidget(save_input_button)

        process_layout.addWidget(self.process_table)
        process_layout.addLayout(process_buttons)

        root.addWidget(process_group)

        # Algorithm Selection
        algorithm_group = QGroupBox("Scheduling Configuration")
        algorithm_layout = QHBoxLayout(algorithm_group)

        algorithm_label = QLabel("Select Algorithm:")

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(
            ["FCFS", "SJF Non-preemptive"]
        )
        self.algorithm_combo.setMinimumWidth(220)

        run_button = QPushButton("Run Scheduling")
        run_button.setObjectName("primaryButton")
        run_button.clicked.connect(self._run_schedule)

        export_button = QPushButton("Export Result CSV")
        export_button.clicked.connect(self._export_result)

        algorithm_layout.addWidget(algorithm_label)
        algorithm_layout.addWidget(self.algorithm_combo)
        algorithm_layout.addStretch()
        algorithm_layout.addWidget(run_button)
        algorithm_layout.addWidget(export_button)

        root.addWidget(algorithm_group)

        # Gantt Chart
        gantt_group = QGroupBox("Gantt Chart")
        gantt_layout = QVBoxLayout(gantt_group)

        self.gantt_chart = GanttChartWidget()
        gantt_layout.addWidget(self.gantt_chart)

        root.addWidget(gantt_group)

        # Performance Summary
        summary_group = QGroupBox("Performance Summary")
        summary_layout = QGridLayout(summary_group)

        self.waiting_label = QLabel("Average Waiting Time: --")
        self.turnaround_label = QLabel("Average Turnaround Time: --")
        self.response_label = QLabel("Average Response Time: --")

        for label in (
            self.waiting_label,
            self.turnaround_label,
            self.response_label,
        ):
            label.setObjectName("metricLabel")

        summary_layout.addWidget(self.waiting_label, 0, 0)
        summary_layout.addWidget(self.turnaround_label, 0, 1)
        summary_layout.addWidget(self.response_label, 1, 0)

        root.addWidget(summary_group)

        # Scheduling Results
        result_group = QGroupBox("Scheduling Results")
        result_layout = QVBoxLayout(result_group)

        self.results_table = QTableWidget(0, 8)
        self.results_table.setHorizontalHeaderLabels(
            [
                "PID",
                "Arrival",
                "Burst",
                "Start",
                "Completion",
                "Waiting",
                "Turnaround",
                "Response",
            ]
        )
        self.results_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.results_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.results_table.setMinimumHeight(220)

        result_layout.addWidget(self.results_table)
        root.addWidget(result_group)

        # Scrollable central widget
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        self.setCentralWidget(scroll)

        # Application styling
        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                color: #1E293B;
                font-family: "Segoe UI";
                font-size: 10pt;
            }

            QLabel#pageTitle {
                font-size: 25pt;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#subtitle {
                color: #64748B;
                font-size: 10pt;
                padding-bottom: 4px;
            }

            QGroupBox {
                background-color: #FFFFFF;
                border: 1px solid #DCE3ED;
                border-radius: 9px;
                margin-top: 12px;
                padding: 15px;
                font-weight: bold;
                color: #243B5A;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 13px;
                padding: 0 5px;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                gridline-color: #E2E8F0;
                selection-background-color: #DBEAFE;
                selection-color: #1E40AF;
            }

            QHeaderView::section {
                background-color: #EAF0F8;
                color: #243B5A;
                padding: 9px;
                border: none;
                font-weight: bold;
            }

            QPushButton {
                background-color: #E2E8F0;
                color: #243B5A;
                border: none;
                border-radius: 6px;
                padding: 9px 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #CBD5E1;
            }

            QPushButton#primaryButton {
                background-color: #2563EB;
                color: white;
                padding: 10px 20px;
            }

            QPushButton#primaryButton:hover {
                background-color: #1D4ED8;
            }

            QComboBox {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
                padding: 8px;
            }

            QLabel#metricLabel {
                color: #1D4ED8;
                font-weight: bold;
                padding: 7px;
            }
        """)

    def _load_initial_data(self):
        sample_path = (
            Path(__file__).resolve().parents[2]
            / "input"
            / "sample_processes.csv"
        )

        try:
            if sample_path.exists():
                processes = load_processes_from_csv(sample_path)
            else:
                processes = (
                    Process("P1", 0, 7),
                    Process("P2", 2, 4),
                    Process("P3", 4, 1),
                    Process("P4", 5, 3),
                )

            self._populate_process_table(processes)

        except (OSError, ValueError) as exc:
            QMessageBox.warning(
                self,
                "Sample Data",
                f"Could not load sample data:\n{exc}",
            )

    def _populate_process_table(self, processes):
        self.process_table.setRowCount(0)

        for process in processes:
            row = self.process_table.rowCount()
            self.process_table.insertRow(row)

            values = [
                process.pid,
                str(process.arrival_time),
                str(process.burst_time),
            ]

            for column, value in enumerate(values):
                self.process_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(value),
                )

        self._clear_results()

    def _add_process(self):
        row = self.process_table.rowCount()
        self.process_table.insertRow(row)

        values = [f"P{row + 1}", "0", "1"]

        for column, value in enumerate(values):
            self.process_table.setItem(
                row,
                column,
                QTableWidgetItem(value),
            )

        self._clear_results()

    def _remove_selected(self):
        selected_rows = sorted(
            {
                index.row()
                for index in self.process_table.selectedIndexes()
            },
            reverse=True,
        )

        if not selected_rows:
            QMessageBox.information(
                self,
                "Remove Process",
                "Please select at least one process.",
            )
            return

        for row in selected_rows:
            self.process_table.removeRow(row)

        self._clear_results()

    def _collect_processes(self) -> tuple[Process, ...]:
        processes = []

        for row in range(self.process_table.rowCount()):
            items = [
                self.process_table.item(row, column)
                for column in range(3)
            ]

            if all(
                item is None or not item.text().strip()
                for item in items
            ):
                continue

            if any(item is None for item in items):
                raise ValueError(
                    f"Row {row + 1}: all three fields are required."
                )

            pid = items[0].text().strip()

            try:
                arrival = int(items[1].text().strip())
                burst = int(items[2].text().strip())
            except ValueError as exc:
                raise ValueError(
                    f"Row {row + 1}: Arrival Time and Burst Time "
                    "must be integers."
                ) from exc

            processes.append(
                Process(
                    pid=pid,
                    arrival_time=arrival,
                    burst_time=burst,
                )
            )

        if not processes:
            raise ValueError("Please enter at least one process.")

        return validate_processes(processes)

    def _run_schedule(self):
        try:
            processes = self._collect_processes()
            algorithm = self.algorithm_combo.currentText()

            if algorithm == "FCFS":
                result = fcfs_schedule(processes)
            else:
                result = sjf_non_preemptive_schedule(processes)

            self.current_result = result
            self._display_result(result)

        except (ValueError, TypeError) as exc:
            QMessageBox.warning(
                self,
                "Invalid Input",
                str(exc),
            )

    def _display_result(self, result: SchedulingResult):
        self.results_table.setRowCount(0)

        for metric in result.metrics:
            row = self.results_table.rowCount()
            self.results_table.insertRow(row)

            values = [
                metric.pid,
                metric.arrival_time,
                metric.burst_time,
                metric.start_time,
                metric.completion_time,
                metric.waiting_time,
                metric.turnaround_time,
                metric.response_time,
            ]

            for column, value in enumerate(values):
                self.results_table.setItem(
                    row,
                    column,
                    QTableWidgetItem(str(value)),
                )

        self.gantt_chart.set_segments(result.segments)

        self.waiting_label.setText(
            f"Average Waiting Time: {result.average_waiting_time:.2f}"
        )
        self.turnaround_label.setText(
            f"Average Turnaround Time: {result.average_turnaround_time:.2f}"
        )
        self.response_label.setText(
            f"Average Response Time: {result.average_response_time:.2f}"
        )

    def _import_csv(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Import Process CSV",
            str(Path.cwd()),
            "CSV Files (*.csv)",
        )

        if not file_path:
            return

        try:
            processes = load_processes_from_csv(file_path)
            self._populate_process_table(processes)

            QMessageBox.information(
                self,
                "Import Successful",
                f"Imported {len(processes)} processes successfully.",
            )

        except (OSError, ValueError) as exc:
            QMessageBox.critical(
                self,
                "CSV Import Error",
                str(exc),
            )

    def _save_input_csv(self):
        try:
            processes = self._collect_processes()
        except (ValueError, TypeError) as exc:
            QMessageBox.warning(self, "Invalid Input", str(exc))
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Process CSV",
            str(Path.cwd() / "processes.csv"),
            "CSV Files (*.csv)",
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".csv"):
            file_path += ".csv"

        try:
            saved_path = save_processes_to_csv(
                processes,
                file_path,
            )

            QMessageBox.information(
                self,
                "Save Successful",
                f"Process data saved to:\n{saved_path}",
            )

        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.critical(
                self,
                "CSV Save Error",
                str(exc),
            )

    def _export_result(self):
        if self.current_result is None:
            QMessageBox.information(
                self,
                "Export Result",
                "Please run a scheduling algorithm first.",
            )
            return

        default_name = (
            "fcfs_result.csv"
            if self.current_result.algorithm == "FCFS"
            else "sjf_result.csv"
        )

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Scheduling Result",
            str(Path.cwd() / default_name),
            "CSV Files (*.csv)",
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".csv"):
            file_path += ".csv"

        try:
            saved_path = export_result_to_csv(
                self.current_result,
                file_path,
                include_summary=True,
            )

            QMessageBox.information(
                self,
                "Export Successful",
                f"Scheduling result exported to:\n{saved_path}",
            )

        except (OSError, ValueError, TypeError) as exc:
            QMessageBox.critical(
                self,
                "CSV Export Error",
                str(exc),
            )

    def _clear_results(self):
        self.current_result = None
        self.results_table.setRowCount(0)
        self.gantt_chart.clear()

        self.waiting_label.setText("Average Waiting Time: --")
        self.turnaround_label.setText("Average Turnaround Time: --")
        self.response_label.setText("Average Response Time: --")
