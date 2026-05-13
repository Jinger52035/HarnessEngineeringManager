"""Full-page workspace detail view with vertical section layout."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QScrollArea,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.entities import Workspace
from core.views.cards import MilestoneCard, OverviewStrip


class _SectionHeader(QLabel):
    """Styled section title within the detail page."""

    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setStyleSheet(
            "font-size: 14px; font-weight: 700; color: #94a3b8; "
            "padding: 12px 0 6px 0; "
            "border-bottom: 1px solid #1e293b; margin-bottom: 8px;"
        )


class DetailPage(QWidget):
    """Full-page detail view for a selected workspace.

    Layout (vertical, scrollable):
        ┌─────────────────────────────────────────┐
        │  Header: workspace name + progress strip│
        ├─────────────────────────────────────────┤
        │  Milestones: 2-column card grid         │
        ├────────────────────┬────────────────────┤
        │  Changelog panel   │  File explorer     │
        └────────────────────┴────────────────────┘
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workspace: Workspace | None = None
        self._build()

    def _build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        self._scroll_content = QWidget()
        self._scroll_content.setStyleSheet("background: transparent;")
        self._page_layout = QVBoxLayout(self._scroll_content)
        self._page_layout.setContentsMargins(28, 20, 28, 20)
        self._page_layout.setSpacing(16)

        # ── Header section ──
        header_frame = QFrame()
        header_frame.setStyleSheet(
            "QFrame { background: #1e293b; border-radius: 12px; "
            "border: 1px solid #334155; }"
        )
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 16, 20, 16)
        header_layout.setSpacing(8)

        self._ws_title = QLabel("")
        self._ws_title.setStyleSheet(
            "font-size: 22px; font-weight: 800; color: #f8fafc;"
        )
        header_layout.addWidget(self._ws_title)

        self._ws_subtitle = QLabel("")
        self._ws_subtitle.setStyleSheet("font-size: 12px; color: #64748b;")
        header_layout.addWidget(self._ws_subtitle)

        self._overview_strip = OverviewStrip()
        header_layout.addWidget(self._overview_strip)

        self._page_layout.addWidget(header_frame)

        # ── Milestones section ──
        self._page_layout.addWidget(_SectionHeader("\u91cc\u7a0b\u7891"))

        self._milestone_grid_container = QWidget()
        self._milestone_grid_container.setStyleSheet("background: transparent;")
        self._milestone_grid = QGridLayout(self._milestone_grid_container)
        self._milestone_grid.setContentsMargins(0, 0, 0, 0)
        self._milestone_grid.setSpacing(8)
        self._page_layout.addWidget(self._milestone_grid_container)

        # ── Bottom split: Changelog + File Explorer ──
        self._page_layout.addWidget(_SectionHeader("\u8be6\u7ec6\u4fe1\u606f"))

        bottom_splitter = QSplitter(Qt.Orientation.Horizontal)
        bottom_splitter.setStyleSheet(
            "QSplitter::handle { background: #334155; width: 1px; }"
        )

        # Changelog panel
        changelog_frame = QFrame()
        changelog_frame.setStyleSheet(
            "QFrame { background: #1e293b; border-radius: 10px; "
            "border: 1px solid #334155; }"
        )
        cl_layout = QVBoxLayout(changelog_frame)
        cl_layout.setContentsMargins(12, 10, 12, 10)

        cl_header = QLabel("\u8fdb\u5ea6\u65e5\u5fd7")
        cl_header.setStyleSheet("font-size: 12px; font-weight: 600; color: #94a3b8;")
        cl_layout.addWidget(cl_header)

        self._changelog_text = QTextEdit()
        self._changelog_text.setReadOnly(True)
        self._changelog_text.setStyleSheet(
            "font-family: 'JetBrains Mono', 'Cascadia Code', monospace; "
            "font-size: 11px; background: #0f172a; color: #cbd5e1; "
            "border: 1px solid #1e293b; border-radius: 6px; padding: 8px;"
        )
        cl_layout.addWidget(self._changelog_text)
        bottom_splitter.addWidget(changelog_frame)

        # File explorer panel
        files_frame = QFrame()
        files_frame.setStyleSheet(
            "QFrame { background: #1e293b; border-radius: 10px; "
            "border: 1px solid #334155; }"
        )
        fe_layout = QVBoxLayout(files_frame)
        fe_layout.setContentsMargins(12, 10, 12, 10)

        fe_header = QLabel("\u6587\u4ef6\u6d4f\u89c8")
        fe_header.setStyleSheet("font-size: 12px; font-weight: 600; color: #94a3b8;")
        fe_layout.addWidget(fe_header)

        file_split = QSplitter(Qt.Orientation.Horizontal)
        self._file_list = QListWidget()
        self._file_list.setMaximumWidth(180)
        self._file_list.currentRowChanged.connect(self._on_file_picked)
        file_split.addWidget(self._file_list)

        self._file_content = QTextEdit()
        self._file_content.setReadOnly(True)
        self._file_content.setStyleSheet(
            "font-family: 'JetBrains Mono', 'Cascadia Code', monospace; "
            "font-size: 11px; background: #0f172a; color: #cbd5e1; "
            "border: 1px solid #1e293b; border-radius: 6px; padding: 8px;"
        )
        file_split.addWidget(self._file_content)
        file_split.setSizes([160, 400])
        fe_layout.addWidget(file_split)
        bottom_splitter.addWidget(files_frame)

        bottom_splitter.setSizes([400, 400])
        bottom_splitter.setMinimumHeight(280)
        self._page_layout.addWidget(bottom_splitter)

        scroll.setWidget(self._scroll_content)
        outer.addWidget(scroll)

    def bind_workspace(self, workspace: Workspace | None):
        self._workspace = workspace
        self._render()

    def refresh(self):
        self._render()

    def _render(self):
        # Clear milestone grid
        while self._milestone_grid.count():
            item = self._milestone_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Clear file explorer
        self._file_list.clear()
        self._file_content.clear()

        if not self._workspace:
            self._ws_title.setText("")
            self._ws_subtitle.setText("")
            self._overview_strip.load_data({}, 0)
            self._changelog_text.clear()
            return

        # Header
        self._ws_title.setText(self._workspace.label)
        bp_info = f"\u84dd\u56fe: {self._workspace.blueprint_id}" if self._workspace.blueprint_id else "\u65e0\u84dd\u56fe"
        self._ws_subtitle.setText(f"{bp_info}  \u00b7  {self._workspace.location}")

        # Milestones
        _meta, milestones = self._workspace.fetch_milestones()
        overview = self._workspace.compute_overview()
        self._overview_strip.load_data(overview["tally"], overview["count"])

        sorted_ms = sorted(milestones, key=lambda m: m.rank)
        cols = 2
        for idx, ms in enumerate(sorted_ms):
            card = MilestoneCard(ms)
            row = idx // cols
            col = idx % cols
            self._milestone_grid.addWidget(card, row, col)

        # Changelog
        changelog = self._workspace.fetch_changelog()
        self._changelog_text.setPlainText(changelog or "(\u6682\u65e0\u8fdb\u5ea6\u65e5\u5fd7)")

        # File listing
        if self._workspace.location.exists():
            for f in sorted(self._workspace.location.iterdir()):
                if f.is_file():
                    self._file_list.addItem(f.name)

    def _on_file_picked(self, row: int):
        if row < 0 or not self._workspace:
            self._file_content.clear()
            return
        filename = self._file_list.item(row).text()
        filepath = self._workspace.location / filename
        try:
            text = filepath.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            text = "(\u65e0\u6cd5\u8bfb\u53d6\u6b64\u6587\u4ef6)"
        self._file_content.setPlainText(text)
