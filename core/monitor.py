"""File system monitor for detecting workspace changes."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QFileSystemWatcher, QObject, Signal


class FileMonitor(QObject):
    """Observes workspace directories for file modifications."""

    change_detected = Signal(str)  # Emits the affected path

    def __init__(self, parent=None):
        super().__init__(parent)
        self._observer = QFileSystemWatcher(self)
        self._observer.fileChanged.connect(self._handle_file_event)
        self._observer.directoryChanged.connect(self._handle_dir_event)
        self._tracked: set[str] = set()

    def observe_workspace(self, workspace_path: Path) -> None:
        """Begin monitoring all relevant files in a workspace directory."""
        self.stop_all()
        if not workspace_path.exists():
            return
        dir_str = str(workspace_path)
        self._observer.addPath(dir_str)
        self._tracked.add(dir_str)
        for entry in workspace_path.iterdir():
            if entry.is_file() and entry.suffix in (".json", ".md", ".sh"):
                entry_str = str(entry)
                self._observer.addPath(entry_str)
                self._tracked.add(entry_str)

    def stop_all(self) -> None:
        """Cease monitoring all paths."""
        if self._tracked:
            self._observer.removePaths(list(self._tracked))
            self._tracked.clear()

    def _handle_file_event(self, path: str) -> None:
        self.change_detected.emit(path)
        # Re-register path since some editors recreate files on save
        if Path(path).exists():
            self._observer.addPath(path)

    def _handle_dir_event(self, path: str) -> None:
        self.change_detected.emit(path)
