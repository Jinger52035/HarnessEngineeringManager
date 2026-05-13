"""Application bootstrap and event loop initialization."""
import sys

from PySide6.QtWidgets import QApplication

from core.settings import DARK_STYLESHEET
from core.shell import AppShell


def bootstrap():
    """Initialize and launch the DevPilot application."""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLESHEET)

    window = AppShell()
    window.show()

    sys.exit(app.exec())
