"""Visual cards and status indicators for milestone tracking."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPen, QLinearGradient, QBrush
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from core.settings import PHASE_PALETTE, PHASE_DISPLAY
from core.entities import Milestone


class PhaseBadge(QLabel):
    """A pill-shaped badge indicating milestone phase."""

    def __init__(self, phase: str, parent=None):
        super().__init__(parent)
        display = PHASE_DISPLAY.get(phase, phase)
        color = PHASE_PALETTE.get(phase, "#6b7280")
        self.setText(f" {display} ")
        self.setStyleSheet(
            f"background-color: {color}; color: white; "
            f"border-radius: 10px; padding: 3px 10px; "
            f"font-size: 11px; font-weight: 600;"
        )
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)


class MilestoneCard(QFrame):
    """A modern card displaying a single milestone's information."""

    def __init__(self, milestone: Milestone, parent=None):
        super().__init__(parent)
        color = PHASE_PALETTE.get(milestone.phase, "#6b7280")
        self.setStyleSheet(
            f"MilestoneCard {{"
            f"  background: #1e293b;"
            f"  border: 1px solid #334155;"
            f"  border-left: 4px solid {color};"
            f"  border-radius: 10px;"
            f"  margin: 4px 8px;"
            f"}}"
            f"MilestoneCard:hover {{"
            f"  background: #273548;"
            f"  border-color: {color};"
            f"}}"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(8)

        # Top row: rank + heading + badge
        top_row = QHBoxLayout()
        rank_lbl = QLabel(f"#{milestone.rank}")
        rank_lbl.setStyleSheet(
            "color: #64748b; font-size: 11px; font-weight: bold; "
            "background: #0f172a; border-radius: 4px; padding: 2px 6px;"
        )
        top_row.addWidget(rank_lbl)

        heading_lbl = QLabel(f"<b>{milestone.heading}</b>")
        heading_lbl.setStyleSheet("font-size: 14px; color: #f1f5f9;")
        top_row.addWidget(heading_lbl, 1)

        top_row.addWidget(PhaseBadge(milestone.phase))
        layout.addLayout(top_row)

        # Description
        outcome_lbl = QLabel(milestone.observable_outcome)
        outcome_lbl.setWordWrap(True)
        outcome_lbl.setStyleSheet("color: #94a3b8; font-size: 12px; line-height: 1.4;")
        layout.addWidget(outcome_lbl)

        # Remarks
        if milestone.remarks:
            remark_lbl = QLabel(f"\u5907\u6ce8: {milestone.remarks}")
            remark_lbl.setStyleSheet(
                "color: #64748b; font-style: italic; font-size: 11px; "
                "padding-top: 4px; border-top: 1px solid #334155;"
            )
            layout.addWidget(remark_lbl)


class OverviewStrip(QWidget):
    """A sleek horizontal progress strip showing phase distribution."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(70)
        self._tally = {"not_started": 0, "in_progress": 0, "blocked": 0, "passing": 0}
        self._count = 0

    def load_data(self, tally: dict, count: int):
        self._tally = tally
        self._count = count
        self.update()

    def paintEvent(self, event):
        if self._count == 0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        bar_width = self.width() - 32
        bar_height = 12
        x_offset = 16
        y_offset = 16

        # Draw rounded background
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#334155"))
        painter.drawRoundedRect(x_offset, y_offset, bar_width, bar_height, 6, 6)

        # Draw phase segments
        sequence = ["passing", "in_progress", "blocked", "not_started"]
        cx = x_offset
        for phase in sequence:
            amount = self._tally.get(phase, 0)
            if amount == 0:
                continue
            seg_width = int(bar_width * amount / self._count)
            if seg_width < 1:
                seg_width = 1
            color = QColor(PHASE_PALETTE.get(phase, "#6b7280"))
            painter.setBrush(color)
            painter.drawRoundedRect(cx, y_offset, seg_width, bar_height, 6, 6)
            cx += seg_width

        # Legend row below
        lx = 16
        ly = 42
        painter.setPen(QPen(QColor("#94a3b8")))
        font = painter.font()
        font.setPointSize(9)
        painter.setFont(font)

        for phase in sequence:
            amount = self._tally.get(phase, 0)
            color = QColor(PHASE_PALETTE.get(phase, "#6b7280"))
            painter.setBrush(color)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(lx, ly, 10, 10, 3, 3)
            painter.setPen(QPen(QColor("#94a3b8")))
            label_text = f"{PHASE_DISPLAY.get(phase, phase)}: {amount}"
            painter.drawText(lx + 14, ly + 9, label_text)
            lx += len(label_text) * 7 + 32

        painter.end()
