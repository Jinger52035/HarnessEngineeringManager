"""Global application settings and constants."""
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
BLUEPRINT_DIR = BASE_DIR / "blueprints"
WORKSPACE_DIR = BASE_DIR / "workspaces"
REGISTRY_PATH = BASE_DIR / "workspace_registry.json"

# Ensure workspaces directory exists
WORKSPACE_DIR.mkdir(exist_ok=True)

WINDOW_TITLE = "DevPilot - Workflow Orchestrator"

# Monitored file names
MILESTONE_FILE = "feature_list.json"
CHANGELOG_FILE = "claude-progress.md"

# Milestone phase colors
PHASE_PALETTE = {
    "not_started": "#6b7280",
    "in_progress": "#3b82f6",
    "blocked": "#ef4444",
    "passing": "#10b981",
}

PHASE_DISPLAY = {
    "not_started": "\u672a\u5f00\u59cb",
    "in_progress": "\u8fdb\u884c\u4e2d",
    "blocked": "\u5df2\u963b\u585e",
    "passing": "\u5df2\u901a\u8fc7",
}

# Modern dark theme stylesheet
DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #0f172a;
    color: #e2e8f0;
    font-family: 'Segoe UI', 'Microsoft YaHei UI', sans-serif;
}
QTabWidget::pane {
    border: 1px solid #1e293b;
    background: #0f172a;
    border-radius: 8px;
}
QTabBar::tab {
    background: #1e293b;
    color: #94a3b8;
    padding: 10px 24px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 13px;
    font-weight: 500;
}
QTabBar::tab:selected {
    background: #1e3a5f;
    color: #f1f5f9;
    border-bottom: 2px solid #3b82f6;
}
QTabBar::tab:hover:!selected {
    background: #273548;
    color: #cbd5e1;
}
QListWidget {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 4px;
    outline: none;
}
QListWidget::item {
    padding: 10px 12px;
    border-radius: 6px;
    margin: 2px 4px;
    color: #e2e8f0;
}
QListWidget::item:selected {
    background: linear-gradient(135deg, #1e3a5f, #1e40af);
    background-color: #1e3a5f;
    color: #ffffff;
}
QListWidget::item:hover:!selected {
    background-color: #273548;
}
QTextEdit {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 8px;
    selection-background-color: #1e40af;
}
QScrollArea {
    background: transparent;
    border: none;
}
QScrollBar:vertical {
    background: #1e293b;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #475569;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background: #64748b;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QSplitter::handle {
    background: #334155;
    width: 1px;
}
QStatusBar {
    background: #0f172a;
    color: #64748b;
    border-top: 1px solid #1e293b;
    font-size: 12px;
    padding: 4px 8px;
}
QComboBox {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 12px;
}
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox QAbstractItemView {
    background: #1e293b;
    color: #e2e8f0;
    selection-background-color: #1e3a5f;
    border: 1px solid #334155;
    border-radius: 4px;
}
QLineEdit {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 8px 12px;
}
QLineEdit:focus {
    border-color: #3b82f6;
}
QPushButton {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 500;
}
QPushButton:hover {
    background: #273548;
    border-color: #3b82f6;
}
QDialog {
    background: #0f172a;
    color: #e2e8f0;
}
QLabel {
    color: #e2e8f0;
}
QCheckBox {
    color: #e2e8f0;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 1px solid #475569;
    background: #1e293b;
}
QCheckBox::indicator:checked {
    background: #3b82f6;
    border-color: #3b82f6;
}
QMenu {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 4px;
}
QMenu::item {
    padding: 8px 24px;
    border-radius: 4px;
}
QMenu::item:selected {
    background: #1e3a5f;
}
QMessageBox {
    background: #0f172a;
}
"""
