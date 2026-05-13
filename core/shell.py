"""Main application shell - page-based navigation architecture."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from core.settings import WINDOW_TITLE, WORKSPACE_DIR
from core.monitor import FileMonitor
from core.entities import Workspace
from core.workspace_service import WorkspaceService
from core.views.toolbar import AppToolbar
from core.views.dashboard import DashboardView
from core.views.detail_page import DetailPage
from core.views.blueprint_explorer import BlueprintExplorer
from core.views.new_workspace_dialog import NewWorkspaceDialog


class AppShell(QMainWindow):
    """Primary application window using stacked page navigation.

    Pages:
        0 - Dashboard (workspace card grid)
        1 - Detail (single workspace full-page view)
        2 - Blueprint explorer
    """

    _PAGE_DASHBOARD = 0
    _PAGE_DETAIL = 1
    _PAGE_BLUEPRINTS = 2

    def __init__(self):
        super().__init__()
        self.setWindowTitle(WINDOW_TITLE)
        self.setMinimumSize(1000, 650)
        self.resize(1200, 780)

        self._service = WorkspaceService()
        self._monitor = FileMonitor(self)
        self._active_workspace: Workspace | None = None

        self._compose_layout()
        self._wire_signals()
        self._navigate_home()

    def _compose_layout(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Top toolbar (always visible)
        self._toolbar = AppToolbar()
        root.addWidget(self._toolbar)

        # Stacked page container
        self._pages = QStackedWidget()

        # Page 0: Dashboard
        self._dashboard = DashboardView()
        self._pages.addWidget(self._dashboard)

        # Page 1: Detail
        self._detail_page = DetailPage()
        self._pages.addWidget(self._detail_page)

        # Page 2: Blueprint explorer
        self._bp_explorer = BlueprintExplorer()
        self._pages.addWidget(self._bp_explorer)

        root.addWidget(self._pages)

        # Status bar
        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)
        self._statusbar.showMessage("\u5c31\u7eea")

    def _wire_signals(self):
        # Toolbar
        self._toolbar.navigate_home.connect(self._navigate_home)
        self._toolbar.action_new.connect(self._on_new_workspace)
        self._toolbar.action_adopt.connect(self._on_adopt_workspace)
        self._toolbar.action_blueprints.connect(self._navigate_blueprints)

        # Dashboard
        self._dashboard.workspace_opened.connect(self._navigate_to_workspace)
        self._dashboard.removal_requested.connect(self._on_remove_workspace)

        # File monitor
        self._monitor.change_detected.connect(self._on_change_detected)

    # ── Navigation ───────────────────────────────────────────

    def _navigate_home(self):
        """Show the dashboard grid."""
        self._active_workspace = None
        self._monitor.stop_all()
        workspaces = self._service.enumerate_workspaces()
        self._dashboard.load_workspaces(workspaces)
        self._pages.setCurrentIndex(self._PAGE_DASHBOARD)
        self._toolbar.set_home_mode()
        self._statusbar.showMessage(f"{len(workspaces)} \u4e2a\u5de5\u4f5c\u533a")

    def _navigate_to_workspace(self, workspace: Workspace):
        """Open the full detail page for a workspace."""
        self._active_workspace = workspace
        self._detail_page.bind_workspace(workspace)
        self._monitor.observe_workspace(workspace.location)
        self._pages.setCurrentIndex(self._PAGE_DETAIL)
        self._toolbar.set_detail_mode(workspace.label)
        self._statusbar.showMessage(f"\u76d1\u63a7\u4e2d: {workspace.location}")

    def _navigate_blueprints(self):
        """Show the blueprint explorer."""
        blueprints = self._service.discover_blueprints()
        self._bp_explorer.load_blueprints(blueprints)
        self._pages.setCurrentIndex(self._PAGE_BLUEPRINTS)
        self._toolbar.set_blueprint_mode()
        self._statusbar.showMessage(f"{len(blueprints)} \u4e2a\u84dd\u56fe\u53ef\u7528")

    # ── Workspace actions ────────────────────────────────────

    def _on_new_workspace(self):
        blueprints = self._service.discover_blueprints()
        if not blueprints:
            QMessageBox.warning(
                self, "\u65e0\u53ef\u7528\u84dd\u56fe",
                "\u5728 blueprints/ \u76ee\u5f55\u4e0b\u6ca1\u6709\u627e\u5230\u4efb\u4f55\u84dd\u56fe\u3002"
            )
            return
        dialog = NewWorkspaceDialog(blueprints, self)
        dialog.exec()
        result = dialog.get_result()
        if result:
            label, blueprint, target_dir = result
            try:
                ws = self._service.provision_workspace(label, blueprint, target_dir)
                self._statusbar.showMessage(f"\u5df2\u521b\u5efa: {label} \u2192 {target_dir / label}")
                # Navigate to the new workspace
                self._navigate_to_workspace(ws)
            except FileExistsError as exc:
                QMessageBox.warning(self, "\u521b\u5efa\u5931\u8d25", str(exc))

    def _on_adopt_workspace(self):
        blueprints = self._service.discover_blueprints()
        if not blueprints:
            QMessageBox.warning(self, "\u65e0\u53ef\u7528\u84dd\u56fe", "\u5728 blueprints/ \u76ee\u5f55\u4e0b\u6ca1\u6709\u627e\u5230\u4efb\u4f55\u84dd\u56fe\u3002")
            return

        dir_path = QFileDialog.getExistingDirectory(self, "\u9009\u62e9\u8981\u5bfc\u5165\u7684\u5de5\u4f5c\u533a\u76ee\u5f55")
        if not dir_path:
            return

        picker = QDialog(self)
        picker.setWindowTitle("\u9009\u62e9\u84dd\u56fe")
        form = QFormLayout(picker)
        combo = QComboBox()
        for bp in blueprints:
            combo.addItem(bp.name, bp)
        ws_path = Path(dir_path)
        detected = self._service.identify_blueprint(ws_path)
        if detected:
            idx = combo.findText(detected.name)
            if idx >= 0:
                combo.setCurrentIndex(idx)
        form.addRow("\u84dd\u56fe:", combo)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(picker.accept)
        btns.rejected.connect(picker.reject)
        form.addRow(btns)

        if picker.exec() != QDialog.DialogCode.Accepted:
            return

        bp_name = combo.currentText()
        try:
            adopted = self._service.adopt_workspace(ws_path, bp_name)
            self._statusbar.showMessage(f"\u5df2\u5bfc\u5165: {adopted.label}")
            self._navigate_to_workspace(adopted)
        except FileExistsError as exc:
            QMessageBox.warning(self, "\u5bfc\u5165\u5931\u8d25", str(exc))
        except FileNotFoundError as exc:
            QMessageBox.warning(self, "\u5bfc\u5165\u5931\u8d25", str(exc))

    def _on_remove_workspace(self, workspace: Workspace):
        is_internal = workspace.location.resolve().is_relative_to(WORKSPACE_DIR.resolve())

        if is_internal:
            answer = QMessageBox.question(
                self, "\u786e\u8ba4\u5220\u9664",
                f"\u786e\u5b9a\u8981\u5220\u9664\u5de5\u4f5c\u533a '{workspace.label}' \u5417\uff1f\n\u6b64\u64cd\u4f5c\u4e0d\u53ef\u6062\u590d\u3002",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if answer == QMessageBox.StandardButton.Yes:
                self._service.destroy_workspace(workspace)
                self._navigate_home()
                self._statusbar.showMessage(f"\u5df2\u5220\u9664: {workspace.label}")
        else:
            answer = QMessageBox.question(
                self, "\u53d6\u6d88\u76d1\u63a7",
                f"\u5de5\u4f5c\u533a '{workspace.label}' \u4e0d\u5728\u672c\u76ee\u5f55\u4e0b\uff0c\u5c06\u4ec5\u53d6\u6d88\u76d1\u63a7\u3002\n\u786e\u5b9a\u7ee7\u7eed\uff1f",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if answer == QMessageBox.StandardButton.Yes:
                self._service.detach_workspace(workspace)
                self._navigate_home()
                self._statusbar.showMessage(f"\u5df2\u53d6\u6d88\u76d1\u63a7: {workspace.label}")

    # ── File monitoring ──────────────────────────────────────

    def _on_change_detected(self, path: str):
        if not hasattr(self, "_debounce_timer"):
            self._debounce_timer = QTimer(self)
            self._debounce_timer.setSingleShot(True)
            self._debounce_timer.timeout.connect(self._perform_refresh)
        self._debounce_timer.start(300)

    def _perform_refresh(self):
        if self._pages.currentIndex() == self._PAGE_DETAIL:
            self._detail_page.refresh()
        self._statusbar.showMessage("\u6587\u4ef6\u53d8\u5316\u5df2\u68c0\u6d4b\uff0c\u89c6\u56fe\u5df2\u5237\u65b0")
