"""Dashboard view showing workspaces as a card grid."""
from __future__ import annotations

import shutil
import subprocess

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from core.settings import PHASE_PALETTE, PHASE_DISPLAY
from core.entities import Workspace


class _MiniProgressBar(QWidget):
    """Compact inline progress bar for dashboard cards."""

    def __init__(self, tally: dict, total: int, parent=None):
        super().__init__(parent)
        self.setFixedHeight(6)
        self._tally = tally
        self._total = total

    def paintEvent(self, event):
        if self._total == 0:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        h = self.height()

        # Background
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#334155"))
        painter.drawRoundedRect(0, 0, w, h, 3, 3)

        # Segments
        cx = 0
        for phase in ["passing", "in_progress", "blocked", "not_started"]:
            count = self._tally.get(phase, 0)
            if count == 0:
                continue
            seg_w = int(w * count / self._total)
            if seg_w < 1:
                seg_w = 1
            painter.setBrush(QColor(PHASE_PALETTE.get(phase, "#6b7280")))
            painter.drawRoundedRect(cx, 0, seg_w, h, 3, 3)
            cx += seg_w
        painter.end()


class WorkspaceGridCard(QFrame):
    """A single workspace card in the dashboard grid."""

    clicked = Signal(object)  # emits Workspace

    def __init__(self, workspace: Workspace, parent=None):
        super().__init__(parent)
        self._workspace = workspace
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(160)
        self.setStyleSheet(
            "WorkspaceGridCard {"
            "  background: #1e293b;"
            "  border: 1px solid #334155;"
            "  border-radius: 12px;"
            "}"
            "WorkspaceGridCard:hover {"
            "  background: #273548;"
            "  border-color: #3b82f6;"
            "}"
        )
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # Top: Blueprint badge + title
        top = QHBoxLayout()
        if self._workspace.blueprint_id:
            badge = QLabel(self._workspace.blueprint_id)
            badge.setStyleSheet(
                "background: #7c3aed; color: white; border-radius: 8px; "
                "padding: 2px 8px; font-size: 10px; font-weight: 600;"
            )
            badge.setFixedHeight(18)
            top.addWidget(badge)
        top.addStretch()
        layout.addLayout(top)

        # Name
        name_lbl = QLabel(self._workspace.label)
        name_lbl.setStyleSheet("font-size: 16px; font-weight: 700; color: #f1f5f9;")
        layout.addWidget(name_lbl)

        # Stats row
        overview = self._workspace.compute_overview()
        total = overview["count"]
        tally = overview["tally"]
        done = tally.get("passing", 0)
        in_prog = tally.get("in_progress", 0)
        blocked = tally.get("blocked", 0)

        stats_row = QHBoxLayout()
        stats_row.setSpacing(16)

        done_lbl = QLabel(f"\u2713 {done}")
        done_lbl.setStyleSheet("color: #10b981; font-size: 12px; font-weight: 600;")
        stats_row.addWidget(done_lbl)

        if in_prog > 0:
            prog_lbl = QLabel(f"\u25b6 {in_prog}")
            prog_lbl.setStyleSheet("color: #3b82f6; font-size: 12px; font-weight: 600;")
            stats_row.addWidget(prog_lbl)

        if blocked > 0:
            block_lbl = QLabel(f"\u2716 {blocked}")
            block_lbl.setStyleSheet("color: #ef4444; font-size: 12px; font-weight: 600;")
            stats_row.addWidget(block_lbl)

        total_lbl = QLabel(f"\u5171 {total} \u9879")
        total_lbl.setStyleSheet("color: #64748b; font-size: 11px;")
        stats_row.addWidget(total_lbl)

        stats_row.addStretch()
        layout.addLayout(stats_row)

        layout.addStretch()

        # Mini progress bar at bottom
        bar = _MiniProgressBar(tally, total)
        layout.addWidget(bar)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._workspace)
        super().mousePressEvent(event)

    def _show_context_menu(self, pos):
        workspace = self._workspace
        menu = QMenu(self)

        if workspace.blueprint_id == "Micro":
            has_agents = (workspace.location / "AGENTS.md").exists()
            has_claude = (workspace.location / "CLAUDE.md").exists()

            if has_agents and has_claude:
                act_copy_agents = QAction("\u590d\u5236\u5de5\u4f5c\u63d0\u793a (AGENTS.md)", self)
                act_copy_agents.triggered.connect(lambda: self._copy_instruction(workspace, "AGENTS.md"))
                menu.addAction(act_copy_agents)

                act_copy_claude = QAction("\u590d\u5236\u5de5\u4f5c\u63d0\u793a (CLAUDE.md)", self)
                act_copy_claude.triggered.connect(lambda: self._copy_instruction(workspace, "CLAUDE.md"))
                menu.addAction(act_copy_claude)

                menu.addSeparator()

                act_run_agents = QAction("\u542f\u52a8\u7ec8\u7aef\u6267\u884c (AGENTS.md)", self)
                act_run_agents.triggered.connect(lambda: self._launch_terminal(workspace, "AGENTS.md"))
                menu.addAction(act_run_agents)

                act_run_claude = QAction("\u542f\u52a8\u7ec8\u7aef\u6267\u884c (CLAUDE.md)", self)
                act_run_claude.triggered.connect(lambda: self._launch_terminal(workspace, "CLAUDE.md"))
                menu.addAction(act_run_claude)
            elif has_agents or has_claude:
                md_name = "AGENTS.md" if has_agents else "CLAUDE.md"
                act_copy = QAction(f"\u590d\u5236\u5de5\u4f5c\u63d0\u793a ({md_name})", self)
                act_copy.triggered.connect(lambda: self._copy_instruction(workspace, md_name))
                menu.addAction(act_copy)
                act_run = QAction(f"\u542f\u52a8\u7ec8\u7aef\u6267\u884c ({md_name})", self)
                act_run.triggered.connect(lambda: self._launch_terminal(workspace, md_name))
                menu.addAction(act_run)

            menu.addSeparator()

            act_import_spec = QAction("\u5bfc\u5165 target.md", self)
            act_import_spec.triggered.connect(lambda: self._import_specification(workspace))
            menu.addAction(act_import_spec)

            if (workspace.location / "target.md").exists():
                act_bootstrap = QAction("\u521d\u59cb\u5316\u5de5\u4f5c\u533a", self)
                act_bootstrap.triggered.connect(lambda: self._bootstrap_workspace(workspace))
                menu.addAction(act_bootstrap)

        menu.addSeparator()
        act_delete = QAction("\u5220\u9664\u5de5\u4f5c\u533a", self)
        act_delete.setProperty("is_destructive", True)
        act_delete.triggered.connect(lambda: self._request_delete(workspace))
        menu.addAction(act_delete)

        if not menu.isEmpty():
            menu.exec(self.mapToGlobal(pos))

    def _copy_instruction(self, workspace: Workspace, md_name: str):
        loc_str = str(workspace.location)
        instruction = f"{loc_str} \u8bf7\u9605\u8bfb{md_name}\u5f00\u59cb\u5de5\u4f5c"
        QApplication.clipboard().setText(instruction)

    def _launch_terminal(self, workspace: Workspace, md_name: str):
        loc_str = str(workspace.location)
        prompt_text = f"\u8bf7\u9605\u8bfb{md_name}\u5f00\u59cb\u5de5\u4f5c"
        subprocess.Popen(
            f'cmd /k cd /d "{loc_str}" && claude "{prompt_text}"',
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

    def _import_specification(self, workspace: Workspace):
        chosen, _ = QFileDialog.getOpenFileName(
            self, "\u9009\u62e9 target.md \u6587\u4ef6", "", "Markdown (*.md);;\u6240\u6709\u6587\u4ef6 (*)"
        )
        if not chosen:
            return
        dest = workspace.location / "target.md"
        shutil.copy2(chosen, dest)
        QMessageBox.information(self, "\u5bfc\u5165\u6210\u529f", f"\u5df2\u5c06\u6587\u4ef6\u5bfc\u5165\u4e3a:\n{dest}")

    def _bootstrap_workspace(self, workspace: Workspace):
        dialog = QDialog(self)
        dialog.setWindowTitle("\u521d\u59cb\u5316\u5de5\u4f5c\u533a\u9009\u9879")
        dlg_layout = QVBoxLayout(dialog)

        vcs_row = QHBoxLayout()
        vcs_label = QLabel("\u7248\u672c\u63a7\u5236\u8f6f\u4ef6:")
        vcs_selector = QComboBox()
        vcs_selector.addItems(["Git", "Perforce (P4)"])
        vcs_row.addWidget(vcs_label)
        vcs_row.addWidget(vcs_selector)
        dlg_layout.addLayout(vcs_row)

        cb_review = QCheckBox("\u9700\u8981\u4eba\u5de5\u68c0\u9a8c\u624d\u80fd\u63d0\u4ea4")
        dlg_layout.addWidget(cb_review)

        btn_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btn_box.accepted.connect(dialog.accept)
        btn_box.rejected.connect(dialog.reject)
        dlg_layout.addWidget(btn_box)

        if dialog.exec() != QDialog.Accepted:
            return

        vcs_choice = vcs_selector.currentText()
        loc_str = str(workspace.location)
        instruction = (
            "\u8bf7\u6267\u884c\u4ee5\u4e0b\u521d\u59cb\u5316\u4efb\u52a1: "
            "1. \u8bfb\u53d6target.md, \u6839\u636e\u5176\u5185\u5bb9\u751f\u6210claude-progress.md\u548cfeature_list.json; "
            "2. \u6839\u636e\u5f53\u524d\u9879\u76ee\u7684\u5b9e\u9645\u89c4\u8303\u548c\u6280\u672f\u6808, \u66f4\u65b0AGENTS.md\u548cinit.sh\u4f7f\u5176\u9002\u914d\u672c\u9879\u76ee"
        )

        if vcs_choice == "Perforce (P4)":
            instruction += (
                "; 3. \u5c06AGENTS.md\u548cCLAUDE.md\u4e2d\u6240\u6709\u7248\u672c\u63a7\u5236\u76f8\u5173\u8bed\u53e5\u66ff\u6362\u4e3aPerforce(P4)\u5bf9\u5e94\u547d\u4ee4: "
                "\u5c06'git log --oneline -5'\u66ff\u6362\u4e3a'p4 changes -m 5 -s submitted ./...'; "
                "\u5c06'\u7528\u6e05\u6670\u7684\u63d0\u4ea4\u4fe1\u606f\u63d0\u4ea4'\u66ff\u6362\u4e3a'\u7528\u6e05\u6670\u7684changelist\u63cf\u8ff0\u6267\u884cp4 submit'; "
                "\u5c06'\u5728\u4ed3\u5e93\u53ef\u5b89\u5168\u6062\u590d\u540e\u63d0\u4ea4'\u66ff\u6362\u4e3a'\u5728\u5de5\u4f5c\u533a\u53ef\u5b89\u5168\u6062\u590d\u540e\u6267\u884cp4 submit'; "
                "\u5c06\u6240\u6709'git commit'\u66ff\u6362\u4e3a'p4 submit'; "
                "\u5c06'\u6700\u8fd1\u63d0\u4ea4'\u66ff\u6362\u4e3a'\u6700\u8fd1changelist'"
            )

        step_n = 4 if vcs_choice == "Perforce (P4)" else 3
        if cb_review.isChecked():
            commit_cmd = "p4 submit" if vcs_choice == "Perforce (P4)" else "git commit"
            instruction += (
                f"; {step_n}. \u4fee\u6539AGENTS.md\u548cCLAUDE.md\u4e2d\u5173\u4e8e\u63d0\u4ea4\u7684\u89c4\u5219: "
                f"\u5c06\u63d0\u4ea4\u76f8\u5173\u89c4\u5219\u6539\u4e3a'\u9700\u8981\u4eba\u5de5\u68c0\u9a8c\u901a\u8fc7\u540e\u624d\u53ef\u4ee5\u63d0\u4ea4\uff0c\u5728\u4eba\u5de5\u786e\u8ba4\u4e4b\u524d\u4e0d\u8981\u6267\u884c{commit_cmd}'"
            )

        subprocess.Popen(
            f'cmd /k cd /d "{loc_str}" && claude "{instruction}"',
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

    def _request_delete(self, workspace: Workspace):
        # Bubble up to parent dashboard
        dashboard = self.parent()
        while dashboard and not isinstance(dashboard, DashboardView):
            dashboard = dashboard.parent()
        if dashboard:
            dashboard.removal_requested.emit(workspace)


class DashboardView(QWidget):
    """Main dashboard showing workspaces as a grid of clickable cards."""

    workspace_opened = Signal(object)  # Emits Workspace
    removal_requested = Signal(object)  # Emits Workspace

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workspaces: list[Workspace] = []
        self._build()

    def _build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        # Scrollable area for the grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background: transparent; border: none; }")

        self._grid_container = QWidget()
        self._grid_container.setStyleSheet("background: transparent;")
        self._grid_layout = QGridLayout(self._grid_container)
        self._grid_layout.setContentsMargins(24, 24, 24, 24)
        self._grid_layout.setSpacing(16)

        scroll.setWidget(self._grid_container)
        outer.addWidget(scroll)

    def load_workspaces(self, workspaces: list[Workspace]):
        """Rebuild the card grid with current workspaces."""
        self._workspaces = workspaces

        # Clear existing cards
        while self._grid_layout.count():
            item = self._grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not workspaces:
            empty_lbl = QLabel("\u6682\u65e0\u5de5\u4f5c\u533a\uff0c\u70b9\u51fb\u201c\u65b0\u5efa\u5de5\u4f5c\u533a\u201d\u5f00\u59cb")
            empty_lbl.setStyleSheet(
                "color: #64748b; font-size: 14px; padding: 60px;"
            )
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._grid_layout.addWidget(empty_lbl, 0, 0, 1, 3)
            return

        # Lay out cards in 3-column grid
        cols = 3
        for idx, ws in enumerate(workspaces):
            card = WorkspaceGridCard(ws)
            card.clicked.connect(self.workspace_opened.emit)
            row = idx // cols
            col = idx % cols
            self._grid_layout.addWidget(card, row, col)

        # Fill remaining cells with spacers to keep cards left-aligned
        remainder = len(workspaces) % cols
        if remainder > 0:
            last_row = len(workspaces) // cols
            for fill_col in range(remainder, cols):
                spacer = QWidget()
                spacer.setFixedHeight(160)
                self._grid_layout.addWidget(spacer, last_row, fill_col)
