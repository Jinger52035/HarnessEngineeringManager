"""Blueprint explorer for browsing available templates and their contents."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.entities import Blueprint


class BlueprintExplorer(QWidget):
    """Interface for browsing blueprints and previewing their assets."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._blueprints: list[Blueprint] = []
        self._active_blueprint: Blueprint | None = None
        self._build_layout()

    def _build_layout(self):
        container = QHBoxLayout(self)
        container.setContentsMargins(0, 0, 0, 0)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left column: blueprint list + asset list
        left_col = QWidget()
        left_layout = QVBoxLayout(left_col)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)

        bp_heading = QLabel("<b>\u53ef\u7528\u84dd\u56fe</b>")
        bp_heading.setStyleSheet("font-size: 14px; color: #f1f5f9;")
        left_layout.addWidget(bp_heading)

        self._bp_list = QListWidget()
        self._bp_list.setMaximumHeight(160)
        self._bp_list.currentRowChanged.connect(self._on_blueprint_picked)
        left_layout.addWidget(self._bp_list)

        self._detail_label = QLabel("")
        self._detail_label.setStyleSheet("color: #64748b; font-size: 11px; padding: 2px;")
        left_layout.addWidget(self._detail_label)

        asset_heading = QLabel("<b>\u84dd\u56fe\u8d44\u4ea7</b>")
        asset_heading.setStyleSheet("font-size: 14px; color: #f1f5f9;")
        left_layout.addWidget(asset_heading)

        self._asset_list = QListWidget()
        self._asset_list.currentRowChanged.connect(self._on_asset_picked)
        left_layout.addWidget(self._asset_list)

        left_col.setMaximumWidth(260)
        splitter.addWidget(left_col)

        # Right column: asset content viewer
        right_col = QWidget()
        right_layout = QVBoxLayout(right_col)
        right_layout.setContentsMargins(12, 12, 12, 12)
        right_layout.setSpacing(8)

        self._preview_title = QLabel("\u9009\u62e9\u84dd\u56fe\u548c\u6587\u4ef6\u67e5\u770b\u5185\u5bb9")
        self._preview_title.setStyleSheet(
            "font-size: 14px; font-weight: 600; color: #f1f5f9; padding: 4px 0;"
        )
        right_layout.addWidget(self._preview_title)

        self._preview_content = QTextEdit()
        self._preview_content.setReadOnly(True)
        self._preview_content.setStyleSheet(
            "font-family: 'JetBrains Mono', 'Cascadia Code', 'Consolas', monospace; "
            "font-size: 12px; background: #0f172a; color: #e2e8f0; "
            "border: 1px solid #334155; border-radius: 8px; padding: 12px;"
        )
        right_layout.addWidget(self._preview_content)

        splitter.addWidget(right_col)
        splitter.setSizes([240, 560])
        container.addWidget(splitter)

    def load_blueprints(self, blueprints: list[Blueprint]):
        """Populate the blueprint browser."""
        self._blueprints = blueprints
        self._bp_list.clear()
        for bp in blueprints:
            self._bp_list.addItem(f"{bp.name} ({len(bp.assets)} \u6587\u4ef6)")
        self._asset_list.clear()
        self._preview_content.clear()
        self._detail_label.setText("")
        self._preview_title.setText("\u9009\u62e9\u84dd\u56fe\u548c\u6587\u4ef6\u67e5\u770b\u5185\u5bb9")

    def _on_blueprint_picked(self, row: int):
        self._asset_list.clear()
        self._preview_content.clear()
        if row < 0 or row >= len(self._blueprints):
            self._active_blueprint = None
            self._detail_label.setText("")
            return
        bp = self._blueprints[row]
        self._active_blueprint = bp
        self._detail_label.setText(f"\u8def\u5f84: {bp.location}")
        for asset in sorted(bp.assets):
            self._asset_list.addItem(asset)
        self._preview_title.setText(f"\u84dd\u56fe: {bp.name}")

    def _on_asset_picked(self, row: int):
        if row < 0 or not self._active_blueprint:
            self._preview_content.clear()
            return
        asset_name = self._asset_list.item(row).text()
        asset_path = self._active_blueprint.location / asset_name
        self._preview_title.setText(f"\u84dd\u56fe: {self._active_blueprint.name} / {asset_name}")
        try:
            content = asset_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            content = "(\u65e0\u6cd5\u8bfb\u53d6\u6b64\u6587\u4ef6)"
        self._preview_content.setPlainText(content)
