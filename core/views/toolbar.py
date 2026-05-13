"""Top application toolbar with navigation and actions."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)


class AppToolbar(QWidget):
    """Persistent top bar with branding, navigation breadcrumb, and action buttons."""

    navigate_home = Signal()
    action_new = Signal()
    action_adopt = Signal()
    action_blueprints = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(56)
        self.setStyleSheet(
            "AppToolbar {"
            "  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            "    stop:0 #0f172a, stop:1 #1e293b);"
            "  border-bottom: 1px solid #334155;"
            "}"
        )
        self._build()

    def _build(self):
        row = QHBoxLayout(self)
        row.setContentsMargins(20, 0, 20, 0)
        row.setSpacing(12)

        # Logo / Home button
        self._home_btn = QPushButton("\u25c0  DevPilot")
        self._home_btn.setStyleSheet(
            "QPushButton { background: transparent; color: #f1f5f9; border: none; "
            "font-size: 16px; font-weight: 700; padding: 8px 12px; }"
            "QPushButton:hover { color: #3b82f6; }"
        )
        self._home_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._home_btn.clicked.connect(self.navigate_home.emit)
        row.addWidget(self._home_btn)

        # Breadcrumb label
        self._breadcrumb = QLabel("")
        self._breadcrumb.setStyleSheet("color: #64748b; font-size: 13px;")
        row.addWidget(self._breadcrumb)

        row.addStretch()

        # Action buttons
        self._btn_new = QPushButton("\u65b0\u5efa\u5de5\u4f5c\u533a")
        self._btn_new.setStyleSheet(
            "QPushButton { background: #3b82f6; color: white; border: none; "
            "padding: 8px 18px; border-radius: 6px; font-weight: 600; font-size: 12px; }"
            "QPushButton:hover { background: #2563eb; }"
        )
        self._btn_new.clicked.connect(self.action_new.emit)
        row.addWidget(self._btn_new)

        self._btn_adopt = QPushButton("\u5bfc\u5165")
        self._btn_adopt.setStyleSheet(
            "QPushButton { background: transparent; color: #10b981; "
            "border: 1px solid #10b981; padding: 8px 18px; "
            "border-radius: 6px; font-weight: 600; font-size: 12px; }"
            "QPushButton:hover { background: #10b98120; }"
        )
        self._btn_adopt.clicked.connect(self.action_adopt.emit)
        row.addWidget(self._btn_adopt)

        self._btn_blueprints = QPushButton("\u84dd\u56fe\u5e93")
        self._btn_blueprints.setStyleSheet(
            "QPushButton { background: transparent; color: #a78bfa; "
            "border: 1px solid #a78bfa; padding: 8px 18px; "
            "border-radius: 6px; font-weight: 600; font-size: 12px; }"
            "QPushButton:hover { background: #a78bfa20; }"
        )
        self._btn_blueprints.clicked.connect(self.action_blueprints.emit)
        row.addWidget(self._btn_blueprints)

    def set_breadcrumb(self, text: str):
        self._breadcrumb.setText(text)

    def set_home_mode(self):
        """Switch to home/dashboard display."""
        self._home_btn.setText("\u25c9  DevPilot")
        self._home_btn.setEnabled(False)
        self._breadcrumb.setText("")

    def set_detail_mode(self, workspace_name: str):
        """Switch to detail view display."""
        self._home_btn.setText("\u25c0  \u8fd4\u56de")
        self._home_btn.setEnabled(True)
        self._breadcrumb.setText(f"  /  {workspace_name}")

    def set_blueprint_mode(self):
        """Switch to blueprint browser display."""
        self._home_btn.setText("\u25c0  \u8fd4\u56de")
        self._home_btn.setEnabled(True)
        self._breadcrumb.setText("  /  \u84dd\u56fe\u5e93")
