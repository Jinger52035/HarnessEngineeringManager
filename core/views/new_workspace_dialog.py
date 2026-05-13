"""Dialog for creating new workspaces from blueprints."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
)

from core.settings import WORKSPACE_DIR
from core.entities import Blueprint


class NewWorkspaceDialog(QDialog):
    """Modal dialog for provisioning a new workspace from a blueprint."""

    def __init__(self, blueprints: list[Blueprint], parent=None):
        super().__init__(parent)
        self.setWindowTitle("\u65b0\u5efa\u5de5\u4f5c\u533a")
        self.setMinimumWidth(520)
        self._blueprints = blueprints
        self._build_layout()

    def _build_layout(self):
        root = QVBoxLayout(self)
        root.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)

        # Workspace name
        self._name_input = QLineEdit()
        self._name_input.setPlaceholderText("\u8f93\u5165\u5de5\u4f5c\u533a\u540d\u79f0 (\u82f1\u6587, \u65e0\u7a7a\u683c)")
        form.addRow("\u5de5\u4f5c\u533a\u540d\u79f0:", self._name_input)

        # Blueprint selector
        self._bp_selector = QComboBox()
        for bp in self._blueprints:
            self._bp_selector.addItem(f"{bp.name} ({len(bp.assets)} \u6587\u4ef6)", bp)
        self._bp_selector.currentIndexChanged.connect(self._on_blueprint_changed)
        form.addRow("\u9009\u62e9\u84dd\u56fe:", self._bp_selector)

        # Target directory
        path_row = QHBoxLayout()
        self._path_input = QLineEdit()
        self._path_input.setText(str(WORKSPACE_DIR))
        self._path_input.setPlaceholderText("\u5de5\u4f5c\u533a\u521b\u5efa\u4f4d\u7f6e")
        path_row.addWidget(self._path_input, 1)
        self._browse_btn = QPushButton("\u6d4f\u89c8...")
        self._browse_btn.clicked.connect(self._on_browse)
        path_row.addWidget(self._browse_btn)
        form.addRow("\u5b58\u653e\u8def\u5f84:", path_row)

        root.addLayout(form)

        # Blueprint asset preview
        preview_label = QLabel("\u84dd\u56fe\u5305\u542b\u6587\u4ef6:")
        preview_label.setStyleSheet("color: #94a3b8; font-size: 12px; margin-top: 8px;")
        root.addWidget(preview_label)
        self._asset_list = QListWidget()
        self._asset_list.setMaximumHeight(120)
        root.addWidget(self._asset_list)

        # Action buttons
        actions = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        actions.accepted.connect(self._validate_and_confirm)
        actions.rejected.connect(self.reject)
        root.addWidget(actions)

        # Show initial blueprint assets
        if self._blueprints:
            self._on_blueprint_changed(0)

    def _on_browse(self):
        chosen = QFileDialog.getExistingDirectory(
            self, "\u9009\u62e9\u5de5\u4f5c\u533a\u5b58\u653e\u76ee\u5f55", self._path_input.text()
        )
        if chosen:
            self._path_input.setText(chosen)

    def _on_blueprint_changed(self, index: int):
        self._asset_list.clear()
        if 0 <= index < len(self._blueprints):
            bp = self._blueprints[index]
            for asset in bp.assets:
                self._asset_list.addItem(asset)

    def _validate_and_confirm(self):
        name = self._name_input.text().strip()
        if not name:
            self._name_input.setFocus()
            return
        if " " in name or "/" in name or "\\" in name:
            self._name_input.setFocus()
            return
        target = self._path_input.text().strip()
        if not target:
            self._path_input.setFocus()
            return
        self.accept()

    def get_result(self) -> tuple[str, Blueprint, Path] | None:
        """Return (workspace_name, blueprint, target_dir) or None if cancelled."""
        if self.result() != QDialog.DialogCode.Accepted:
            return None
        name = self._name_input.text().strip()
        idx = self._bp_selector.currentIndex()
        if idx < 0 or idx >= len(self._blueprints):
            return None
        target = Path(self._path_input.text().strip())
        return name, self._blueprints[idx], target
