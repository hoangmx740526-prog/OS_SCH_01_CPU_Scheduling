from collections.abc import Sequence

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from src.core.process import ScheduleSegment


class GanttChartWidget(QWidget):
    """Custom widget for displaying a CPU scheduling Gantt chart."""

    COLORS = [
        "#2563EB",
        "#0D9488",
        "#D97706",
        "#7C3AED",
        "#DB2777",
        "#0891B2",
        "#65A30D",
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._segments: tuple[ScheduleSegment, ...] = ()
        self.setMinimumHeight(165)

    def set_segments(self, segments: Sequence[ScheduleSegment]) -> None:
        self._segments = tuple(segments)
        self.update()

    def clear(self) -> None:
        self._segments = ()
        self.update()

    def _color_for_pid(self, pid: str | None) -> QColor:
        if pid is None:
            return QColor("#94A3B8")

        index = sum(ord(char) for char in pid) % len(self.COLORS)
        return QColor(self.COLORS[index])

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#FFFFFF"))

        if not self._segments:
            painter.setPen(QColor("#94A3B8"))
            painter.setFont(QFont("Segoe UI", 11))
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Run an algorithm to display the Gantt Chart.",
            )
            painter.end()
            return

        left = 36.0
        right = float(self.width()) - 30.0
        chart_width = max(1.0, right - left)

        max_time = max(s.end_time for s in self._segments)
        if max_time <= 0:
            painter.end()
            return

        chart_y = 54.0
        chart_height = 48.0

        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QColor("#334155"))
        painter.drawText(36, 27, "CPU execution timeline")

        for segment in self._segments:
            x = left + segment.start_time / max_time * chart_width
            width = (
                (segment.end_time - segment.start_time)
                / max_time
                * chart_width
            )

            rect = QRectF(x, chart_y, max(width, 1.0), chart_height)
            painter.setPen(QPen(QColor("#FFFFFF"), 1))
            painter.setBrush(self._color_for_pid(segment.pid))
            painter.drawRoundedRect(rect, 5, 5)

            if width >= 28:
                painter.setPen(QColor("#FFFFFF"))
                painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                painter.drawText(
                    rect,
                    Qt.AlignmentFlag.AlignCenter,
                    segment.label,
                )

            painter.setPen(QColor("#475569"))
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(
                QRectF(x - 20, 108, 40, 22),
                Qt.AlignmentFlag.AlignCenter,
                str(segment.start_time),
            )

        final_x = left + chart_width
        painter.drawText(
            QRectF(final_x - 20, 108, 40, 22),
            Qt.AlignmentFlag.AlignCenter,
            str(self._segments[-1].end_time),
        )

        painter.end()
