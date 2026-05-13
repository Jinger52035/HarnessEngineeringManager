"""Workspace and blueprint management service."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.settings import WORKSPACE_DIR, REGISTRY_PATH, BLUEPRINT_DIR
from core.entities import Workspace, Blueprint


class WorkspaceService:
    """Provides CRUD operations for workspaces and blueprint discovery."""

    def __init__(self):
        self._blueprint_root = BLUEPRINT_DIR
        self._workspace_root = WORKSPACE_DIR
        self._registry_path = REGISTRY_PATH

    # ── Registry persistence ─────────────────────────────────

    def _read_registry(self) -> list[dict]:
        """Load the workspace registry from disk."""
        if not self._registry_path.exists():
            return []
        try:
            content = json.loads(self._registry_path.read_text(encoding="utf-8"))
            return content if isinstance(content, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _write_registry(self, records: list[dict]) -> None:
        """Persist the workspace registry to disk."""
        self._registry_path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _add_to_registry(self, label: str, location: Path, blueprint_id: str) -> None:
        """Insert a workspace record into the registry."""
        records = self._read_registry()
        loc_str = str(location.resolve())
        records = [r for r in records if r.get("path") != loc_str]
        records.append({
            "name": label,
            "path": loc_str,
            "template": blueprint_id,
        })
        self._write_registry(records)

    def _remove_from_registry(self, location: Path) -> None:
        """Remove a workspace record from the registry."""
        records = self._read_registry()
        loc_str = str(location.resolve())
        records = [r for r in records if r.get("path") != loc_str]
        self._write_registry(records)

    # ── Blueprint discovery ──────────────────────────────────

    def discover_blueprints(self) -> list[Blueprint]:
        """Scan for available blueprints."""
        if not self._blueprint_root.exists():
            return []
        found = []
        for candidate in sorted(self._blueprint_root.iterdir()):
            bp = Blueprint.from_directory(candidate)
            if bp:
                found.append(bp)
        return found

    # ── Workspace operations ─────────────────────────────────

    def enumerate_workspaces(self) -> list[Workspace]:
        """List all registered workspaces plus any in the default directory."""
        visited: set[str] = set()
        result: list[Workspace] = []

        for record in self._read_registry():
            loc = Path(record.get("path", ""))
            if loc.is_dir() and str(loc) not in visited:
                visited.add(str(loc))
                result.append(Workspace(
                    label=record.get("name", loc.name),
                    location=loc,
                    blueprint_id=record.get("template", ""),
                ))

        if self._workspace_root.exists():
            for d in sorted(self._workspace_root.iterdir()):
                if d.is_dir() and str(d.resolve()) not in visited:
                    visited.add(str(d.resolve()))
                    result.append(Workspace(label=d.name, location=d))

        return sorted(result, key=lambda w: w.label)

    def provision_workspace(self, label: str, blueprint: Blueprint, target_dir: Path | None = None) -> Workspace:
        """Create a new workspace from a blueprint.

        Args:
            label: Workspace name (used as folder name)
            blueprint: Blueprint to instantiate from
            target_dir: Parent directory for the new workspace.
                       Defaults to the standard workspaces directory.
        """
        parent = target_dir if target_dir else self._workspace_root
        parent.mkdir(parents=True, exist_ok=True)
        destination = parent / label
        if destination.exists():
            raise FileExistsError(f"\u5de5\u4f5c\u533a '{label}' \u5728\u8be5\u8def\u5f84\u4e0b\u5df2\u5b58\u5728: {destination}")
        shutil.copytree(blueprint.location, destination)
        self._add_to_registry(label, destination, blueprint.name)
        return Workspace(label=label, location=destination, blueprint_id=blueprint.name)

    def destroy_workspace(self, workspace: Workspace) -> None:
        """Permanently delete a workspace and its registry entry."""
        self._remove_from_registry(workspace.location)
        if workspace.location.exists():
            shutil.rmtree(workspace.location)

    def detach_workspace(self, workspace: Workspace) -> None:
        """Remove workspace from registry without deleting files."""
        self._remove_from_registry(workspace.location)

    def find_workspace(self, label: str) -> Workspace | None:
        """Locate a specific workspace by its label."""
        for ws in self.enumerate_workspaces():
            if ws.label == label:
                return ws
        return None

    # ── Import ───────────────────────────────────────────────

    def identify_blueprint(self, workspace_path: Path) -> Blueprint | None:
        """Attempt to detect which blueprint matches an existing directory."""
        if not workspace_path.is_dir():
            return None
        existing_files = {f.name for f in workspace_path.iterdir() if f.is_file()}
        if not existing_files:
            return None

        top_match: Blueprint | None = None
        top_score = 0

        for bp in self.discover_blueprints():
            bp_files = set(bp.assets)
            overlap = len(existing_files & bp_files)
            if bp_files and overlap > top_score:
                top_score = overlap
                top_match = bp

        return top_match if top_score > 0 else None

    def adopt_workspace(self, workspace_path: Path, blueprint_id: str) -> Workspace:
        """Register an existing directory as a managed workspace.

        Does NOT copy files - only adds to the registry.
        """
        resolved = workspace_path.resolve()
        if not resolved.is_dir():
            raise FileNotFoundError(f"\u76ee\u5f55\u4e0d\u5b58\u5728: {resolved}")

        records = self._read_registry()
        for r in records:
            if r.get("path") == str(resolved):
                raise FileExistsError(f"\u8be5\u5de5\u4f5c\u533a\u5df2\u5728\u7ba1\u7406\u5217\u8868\u4e2d: {resolved}")

        label = resolved.name
        self._add_to_registry(label, resolved, blueprint_id)
        return Workspace(label=label, location=resolved, blueprint_id=blueprint_id)
