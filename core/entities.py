"""Domain entities for workspaces and blueprints."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from core.settings import MILESTONE_FILE, CHANGELOG_FILE


@dataclass
class Milestone:
    """Represents a single deliverable within a workspace."""
    uid: str
    rank: int
    domain: str
    heading: str
    observable_outcome: str
    phase: str
    checks: list[str] = field(default_factory=list)
    proof: list[str] = field(default_factory=list)
    remarks: str = ""


@dataclass
class Workspace:
    """An active workspace instance derived from a blueprint."""
    label: str
    location: Path
    blueprint_id: str = ""

    @property
    def milestone_path(self) -> Path:
        return self.location / MILESTONE_FILE

    @property
    def changelog_path(self) -> Path:
        return self.location / CHANGELOG_FILE

    def fetch_milestones(self) -> tuple[dict, list[Milestone]]:
        """Parse milestone definitions from the workspace."""
        fp = self.milestone_path
        if not fp.exists():
            return {}, []
        try:
            payload = json.loads(fp.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}, []
        items = []
        for entry in payload.get("features", []):
            items.append(Milestone(
                uid=entry.get("id", ""),
                rank=entry.get("priority", 0),
                domain=entry.get("area", ""),
                heading=entry.get("title", ""),
                observable_outcome=entry.get("user_visible_behavior", ""),
                phase=entry.get("status", "not_started"),
                checks=entry.get("verification", []),
                proof=entry.get("evidence", []),
                remarks=entry.get("notes", ""),
            ))
        metadata = {k: v for k, v in payload.items() if k != "features"}
        return metadata, items

    def fetch_changelog(self) -> str:
        """Read the progress changelog content."""
        fp = self.changelog_path
        if not fp.exists():
            return ""
        try:
            return fp.read_text(encoding="utf-8")
        except OSError:
            return ""

    def compute_overview(self) -> dict:
        """Generate a quick status overview for this workspace."""
        _, milestones = self.fetch_milestones()
        tally = {"not_started": 0, "in_progress": 0, "blocked": 0, "passing": 0}
        for m in milestones:
            tally[m.phase] = tally.get(m.phase, 0) + 1
        return {
            "count": len(milestones),
            "tally": tally,
        }


@dataclass
class Blueprint:
    """A reusable template for creating new workspaces."""
    name: str
    location: Path
    assets: list[str] = field(default_factory=list)

    @classmethod
    def from_directory(cls, path: Path) -> Optional["Blueprint"]:
        if not path.is_dir():
            return None
        assets = [f.name for f in path.iterdir() if f.is_file()]
        if not assets:
            return None
        return cls(name=path.name, location=path, assets=assets)
