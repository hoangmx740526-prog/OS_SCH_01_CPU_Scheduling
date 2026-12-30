import os

# Run Qt tests without requiring a physical display.
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from pathlib import Path

import pytest
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QMessageBox,
    QPushButton,
)

from src.core.process import Process
from src.gui.gantt_chart import GanttChartWidget
from src.gui.main_window import MainWindow


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    yield app


@pytest.fixture
def window(qapp):
    main_window = MainWindow()
    main_window.show()
    qapp.processEvents()

    yield main_window

    main_window.close()
    qapp.processEvents()


def sample_processes():
    return (
        Process("P1", 0, 7),
        Process("P2", 2, 4),
        Process("P3", 4, 1),
        Process("P4", 5, 3),
    )


def click_button(window, text):
    buttons = window.findChildren(QPushButton)
    button = next((item for item in buttons if item.text() == text), None)

    assert button is not None, f"Button not found: {text}"

    QTest.mouseClick(button, Qt.MouseButton.LeftButton)
    QApplication.processEvents()


def read_process_rows(window):
    rows = []

    for row in range(window.process_table.rowCount()):
        rows.append(
            tuple(
                window.process_table.item(row, column).text()
                for column in range(3)
            )
        )

    return rows


def load_sample_into_window(window):
    window._populate_process_table(sample_processes())


def test_main_window_initializes(window):
    assert window.windowTitle() == "OS_SCH_01 - CPU Scheduling Simulator"
    assert window.process_table.columnCount() == 3
    assert window.results_table.columnCount() == 8
    assert window.algorithm_combo.count() == 2
    assert window.process_table.rowCount() == 4
    assert window.current_result is None


def test_add_process(window):
    load_sample_into_window(window)

    click_button(window, "Add Process")

    assert window.process_table.rowCount() == 5
    assert read_process_rows(window)[-1] == ("P5", "0", "1")
    assert window.current_result is None


def test_edit_process(window):
    load_sample_into_window(window)

    click_button(window, "Add Process")

    window.process_table.item(4, 0).setText("P5")
    window.process_table.item(4, 1).setText("15")
    window.process_table.item(4, 2).setText("4")

    processes = window._collect_processes()

    assert processes[-1] == Process("P5", 15, 4)


def test_remove_selected_process(window):
    load_sample_into_window(window)

    window.process_table.selectRow(1)
    click_button(window, "Remove Selected")

    assert window.process_table.rowCount() == 3
    assert [row[0] for row in read_process_rows(window)] == [
        "P1",
        "P3",
        "P4",
    ]


def test_fcfs_scheduling_from_gui(window):
    load_sample_into_window(window)
    window.algorithm_combo.setCurrentText("FCFS")

    click_button(window, "Run Scheduling")

    assert window.current_result is not None
    assert window.current_result.algorithm == "FCFS"
    assert [segment.label for segment in window.current_result.segments] == [
        "P1",
        "P2",
        "P3",
        "P4",
    ]

    assert window.results_table.rowCount() == 4
    assert window.waiting_label.text() == "Average Waiting Time: 4.75"
    assert window.turnaround_label.text() == "Average Turnaround Time: 8.50"
    assert window.response_label.text() == "Average Response Time: 4.75"


def test_sjf_scheduling_from_gui(window):
    load_sample_into_window(window)
    window.algorithm_combo.setCurrentText("SJF Non-preemptive")

    click_button(window, "Run Scheduling")

    assert window.current_result is not None
    assert window.current_result.algorithm == "SJF Non-preemptive"
    assert [segment.label for segment in window.current_result.segments] == [
        "P1",
        "P3",
        "P4",
        "P2",
    ]

    assert window.results_table.rowCount() == 4
    assert window.waiting_label.text() == "Average Waiting Time: 3.75"
    assert window.turnaround_label.text() == "Average Turnaround Time: 7.50"
    assert window.response_label.text() == "Average Response Time: 3.75"


def test_fcfs_gui_displays_idle_segments(window):
    processes = (
        Process("P1", 2, 3),
        Process("P2", 10, 2),
    )
    window._populate_process_table(processes)

    window.algorithm_combo.setCurrentText("FCFS")
    click_button(window, "Run Scheduling")

    assert [segment.label for segment in window.current_result.segments] == [
        "IDLE",
        "P1",
        "IDLE",
        "P2",
    ]

    assert window.waiting_label.text() == "Average Waiting Time: 0.00"
    assert window.turnaround_label.text() == "Average Turnaround Time: 2.50"
    assert window.response_label.text() == "Average Response Time: 0.00"


def test_invalid_burst_time_shows_warning(window, monkeypatch):
    load_sample_into_window(window)
    window.process_table.item(3, 2).setText("0")

    messages = []
    monkeypatch.setattr(
        QMessageBox,
        "warning",
        lambda *args, **kwargs: messages.append(args),
    )

    click_button(window, "Run Scheduling")

    assert messages
    assert messages[0][1] == "Invalid Input"
    assert "Burst time must be greater than zero." in messages[0][2]
    assert window.current_result is None


def test_duplicate_process_id_shows_warning(window, monkeypatch):
    processes = (
        Process("P1", 0, 3),
        Process("P1", 2, 4),
    )
    window._populate_process_table(processes)

    messages = []
    monkeypatch.setattr(
        QMessageBox,
        "warning",
        lambda *args, **kwargs: messages.append(args),
    )

    click_button(window, "Run Scheduling")

    assert messages
    assert "Duplicate process ID: P1" in messages[0][2]
    assert window.current_result is None


def test_import_valid_csv(window, monkeypatch, tmp_path):
    csv_path = tmp_path / "valid_processes.csv"
    csv_path.write_text(
        "pid,arrival_time,burst_time\n"
        "P1,0,7\n"
        "P2,2,4\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        lambda *args, **kwargs: (str(csv_path), "CSV Files (*.csv)"),
    )
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda *args, **kwargs: None,
    )

    click_button(window, "Import CSV")

    assert read_process_rows(window) == [
        ("P1", "0", "7"),
        ("P2", "2", "4"),
    ]


def test_import_invalid_csv_keeps_existing_rows(window, monkeypatch, tmp_path):
    load_sample_into_window(window)
    original_rows = read_process_rows(window)

    csv_path = tmp_path / "duplicate_processes.csv"
    csv_path.write_text(
        "pid,arrival_time,burst_time\n"
        "P1,0,3\n"
        "P1,2,4\n",
        encoding="utf-8",
    )

    messages = []

    monkeypatch.setattr(
        QFileDialog,
        "getOpenFileName",
        lambda *args, **kwargs: (str(csv_path), "CSV Files (*.csv)"),
    )
    monkeypatch.setattr(
        QMessageBox,
        "critical",
        lambda *args, **kwargs: messages.append(args),
    )

    click_button(window, "Import CSV")

    assert messages
    assert messages[0][1] == "CSV Import Error"
    assert "Duplicate process ID: P1" in messages[0][2]
    assert read_process_rows(window) == original_rows


def test_save_input_csv(window, monkeypatch, tmp_path):
    load_sample_into_window(window)
    csv_path = tmp_path / "saved_processes.csv"

    monkeypatch.setattr(
        QFileDialog,
        "getSaveFileName",
        lambda *args, **kwargs: (str(csv_path), "CSV Files (*.csv)"),
    )
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda *args, **kwargs: None,
    )

    click_button(window, "Save Input CSV")

    assert csv_path.exists()

    content = csv_path.read_text(encoding="utf-8-sig")
    assert "pid,arrival_time,burst_time" in content
    assert "P1,0,7" in content
    assert "P4,5,3" in content


def test_export_result_csv(window, monkeypatch, tmp_path):
    load_sample_into_window(window)
    window.algorithm_combo.setCurrentText("FCFS")
    window._run_schedule()

    csv_path = tmp_path / "fcfs_result.csv"

    monkeypatch.setattr(
        QFileDialog,
        "getSaveFileName",
        lambda *args, **kwargs: (str(csv_path), "CSV Files (*.csv)"),
    )
    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda *args, **kwargs: None,
    )

    click_button(window, "Export Result CSV")

    assert csv_path.exists()

    content = csv_path.read_text(encoding="utf-8-sig")
    assert "start_time,completion_time,waiting_time" in content
    assert "P1,0,7,0,7,0,7,0" in content
    assert "AVERAGE" in content


def test_export_without_result_shows_information(window, monkeypatch):
    messages = []

    monkeypatch.setattr(
        QMessageBox,
        "information",
        lambda *args, **kwargs: messages.append(args),
    )

    click_button(window, "Export Result CSV")

    assert messages
    assert messages[0][1] == "Export Result"
    assert "Please run a scheduling algorithm first." in messages[0][2]


def test_gantt_widget_stores_clears_and_renders_segments(qapp):
    widget = GanttChartWidget()
    widget.resize(700, 165)

    processes = (
        Process("P1", 2, 3),
        Process("P2", 10, 2),
    )

    from src.algorithms.fcfs import fcfs_schedule

    result = fcfs_schedule(processes)

    widget.set_segments(result.segments)
    assert widget._segments == result.segments

    widget.show()
    qapp.processEvents()

    pixmap = QPixmap(widget.size())
    widget.render(pixmap)

    assert not pixmap.isNull()

    widget.clear()
    assert widget._segments == ()

    widget.close()
