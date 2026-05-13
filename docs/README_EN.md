# DevPilot - Workflow Orchestrator

DevPilot is a desktop workflow orchestration tool designed for managing long-running AI-assisted programming workflows. It provides a visual workspace management interface with milestone tracking, real-time file monitoring, and a blueprint template system.

---

## Technical Architecture

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| GUI Framework | PySide6 (Qt 6.5+) |
| Architecture | Layered architecture + Signal/Slot communication |
| Persistence | JSON (registry, milestones) + Markdown (changelogs) |
| File Monitoring | Qt QFileSystemWatcher |
| Theming | QSS (Qt Style Sheets) global dark theme |

### Directory Structure

```
DevPilot/
├── launcher.py                 # Application entry point
├── requirements.txt            # Python dependencies
├── workspace_registry.json     # Workspace registry (generated at runtime)
│
├── core/                       # Core application package
│   ├── __init__.py
│   ├── application.py          # App bootstrap & event loop init
│   ├── settings.py             # Global constants & theme styles
│   ├── entities.py             # Domain entity definitions
│   ├── workspace_service.py    # Workspace/Blueprint CRUD service
│   ├── monitor.py              # File system change monitor
│   ├── shell.py                # Main window layout & orchestration
│   │
│   └── views/                  # UI view components
│       ├── __init__.py
│       ├── toolbar.py          # Top navigation toolbar
│       ├── dashboard.py        # Workspace card grid dashboard
│       ├── detail_page.py      # Full-page workspace detail view
│       ├── cards.py            # Milestone cards & progress visuals
│       ├── new_workspace_dialog.py  # New workspace dialog
│       └── blueprint_explorer.py    # Blueprint browser
│
├── blueprints/                 # Blueprint template library
│   └── Micro/                  # "Micro" long-running workflow blueprint
│       ├── AGENTS.md
│       ├── CLAUDE.md
│       ├── feature_list.json
│       ├── claude-progress.md
│       └── init.sh
│
└── workspaces/                 # Default workspace directory
```

### Core Modules

#### `core/settings.py` — Global Configuration

Centralizes all path constants, status color palettes, and the global QSS dark theme stylesheet. Colors follow the Tailwind CSS Slate palette:

- Primary background: `#0f172a` (slate-900)
- Panel background: `#1e293b` (slate-800)
- Borders: `#334155` (slate-700)
- Accent: `#3b82f6` (blue-500)
- Success: `#10b981` (emerald-500)
- Danger: `#ef4444` (red-500)

#### `core/entities.py` — Domain Entities

Defines three core dataclasses:

- **`Milestone`** — A single deliverable (rank, domain, phase status, verification checks, evidence)
- **`Workspace`** — An active workspace instance (provides milestone loading, changelog reading, status overview)
- **`Blueprint`** — A reusable template (contains an asset file list)

#### `core/workspace_service.py` — Service Layer

The `WorkspaceService` class encapsulates all business operations:

| Method | Purpose |
|--------|---------|
| `discover_blueprints()` | Scan the `blueprints/` directory for available blueprints |
| `enumerate_workspaces()` | List all registered workspaces |
| `provision_workspace()` | Create a new workspace from a blueprint |
| `adopt_workspace()` | Import an existing directory as a workspace |
| `destroy_workspace()` | Permanently delete a workspace (including files) |
| `detach_workspace()` | Unregister only (preserve files) |
| `identify_blueprint()` | Auto-detect blueprint type via file matching |

The registry is stored as JSON in `workspace_registry.json`:

```json
[
  {
    "name": "workspace-label",
    "path": "C:/absolute/path/to/workspace",
    "template": "Micro"
  }
]
```

#### `core/monitor.py` — File Monitor

`FileMonitor` is built on Qt's `QFileSystemWatcher`:

- Monitors `.json`, `.md`, `.sh` files
- Watches the workspace root directory
- Auto-re-registers paths when editors replace files (delete + recreate)
- Emits `change_detected` signal to notify upper layers

#### `core/shell.py` — Main Window

`AppShell` uses a page-based navigation architecture (`QStackedWidget`) instead of a traditional Tab + Splitter layout:

- **Page 0 — Dashboard**: Workspace card grid in a 3-column layout
- **Page 1 — Detail**: Full-page view of a single workspace
- **Page 2 — Blueprints**: Blueprint explorer

Pages are navigated via toolbar buttons and breadcrumbs. File changes are coalesced using a 300ms debounce timer.

#### `core/views/` — UI View Components

| Component | Responsibility |
|-----------|---------------|
| `AppToolbar` | Fixed top toolbar: branding, breadcrumb navigation, action buttons |
| `DashboardView` | Main dashboard displaying all workspaces as a card grid |
| `WorkspaceGridCard` | Individual workspace card (mini progress bar, stats, context menu) |
| `DetailPage` | Full-page detail: Header → 2-column milestone grid → bottom changelog/files side-by-side |
| `MilestoneCard` | Milestone card with status color accent, rank badge, hover effects |
| `OverviewStrip` | Custom-painted horizontal progress bar (rounded segments + legend) |
| `PhaseBadge` | Pill-shaped status badge |
| `NewWorkspaceDialog` | Form dialog for creating new workspaces |
| `BlueprintExplorer` | Blueprint list + asset content preview |

### Data Flow

```
User Action → AppShell → WorkspaceService → File System (workspaces/, registry.json)
                             ↓
                       Update Entities
                             ↓
                       Emit Qt Signal
                             ↓
                    Views respond via Slots
                             ↓
                   FileMonitor detects external changes
                             ↓
                   Debounced full refresh
```

### Milestone Status System

| Status Key | Display | Color |
|------------|---------|-------|
| `not_started` | Not Started | `#6b7280` (gray) |
| `in_progress` | In Progress | `#3b82f6` (blue) |
| `blocked` | Blocked | `#ef4444` (red) |
| `passing` | Passing | `#10b981` (green) |

---

## Installation

### Prerequisites

- Python 3.11 or higher
- pip package manager

### Setup

```bash
# Navigate to project directory
cd DevPilot

# Install dependencies
pip install -r requirements.txt
```

Only one dependency is required: `PySide6`.

---

## Usage Guide

### Launch

```bash
python launcher.py
```

### Interface Overview

The application uses a page-based navigation architecture controlled by the top toolbar:

- **Dashboard** (home) — Displays all workspaces as a clickable card grid
- **Workspace Detail** — Full-page view: Header → 2-column milestone grid → changelog and file explorer side-by-side
- **Blueprint Library** — Browse available blueprint templates and preview their contents

The top toolbar is always visible, providing "Back" navigation, breadcrumb path display, and quick-action buttons (New / Import / Blueprints).

### Create a New Workspace

1. Click the **New Workspace** button in the toolbar
2. Enter a workspace name (English, no spaces)
3. Select a blueprint template (defaults to "Micro")
4. Choose a target directory (defaults to `workspaces/`)
5. Confirm

All files from the blueprint will be copied to the target directory.

### Import an Existing Workspace

1. Click the **Import** button
2. Select the directory to import
3. The system will auto-detect the matching blueprint type
4. Confirm the blueprint selection

Import does not copy or modify any files in the target directory — it only registers the path.

### View Workspace Details

Click any workspace card on the dashboard to enter the full-page detail view:

- **Header** — Workspace name, blueprint info, path, progress overview bar
- **Milestone Grid** — 2-column card grid showing all features and their status
- **Bottom Split** — Changelog on the left, file explorer on the right (resizable via drag)

Click the toolbar "Back" button to return to the dashboard.

### Context Menu (Micro Blueprint)

Right-click a Micro-type workspace card on the dashboard for these actions:

| Action | Description |
|--------|-------------|
| Copy Work Prompt | Copy a path + instruction string to clipboard |
| Launch Terminal | Open a new CMD window and auto-execute a Claude command |
| Import target.md | Select a .md file to copy into the workspace as a spec |
| Initialize Workspace | Auto-generate milestones and progress files from target.md |

### Initialize Workspace

The initialization dialog provides options:

- **Version Control** — Choose Git or Perforce (P4); initialization will replace VCS commands accordingly
- **Manual Review** — When checked, commit rules will require human approval before execution

### Delete Workspace

Right-click a workspace card → "Delete Workspace":

- **Internal workspaces** (in `workspaces/`): Confirmation deletes both the registry entry and files
- **External workspaces** (imported): Only removes from registry, files are preserved

### Real-Time Monitoring

When viewing a workspace detail page, the system automatically monitors file changes:

- Watches `.json`, `.md`, `.sh` file types
- UI auto-refreshes within 300ms after external tools (e.g., AI agents) modify files
- Status bar displays current monitoring state

---

## Blueprint Template System

### Micro Blueprint

Designed for long-running AI-assisted programming workflows:

| File | Purpose |
|------|---------|
| `AGENTS.md` | Workflow specification and process guidelines for coding agents |
| `CLAUDE.md` | Claude-specific working guidelines |
| `feature_list.json` | Milestone definitions (priority, verification steps, status tracking) |
| `claude-progress.md` | Session-based progress log template |
| `init.sh` | Project initialization script |

### Custom Blueprints

Create a new folder under `blueprints/` to add a custom blueprint:

```
blueprints/
└── MyTemplate/
    ├── any-file.md
    ├── config.json
    └── setup.sh
```

All files in the blueprint directory will be copied when creating a workspace.

---

## feature_list.json Format

```json
{
  "project": "Project Name",
  "version": "1.0",
  "features": [
    {
      "id": "F001",
      "priority": 1,
      "area": "Feature Domain",
      "title": "Feature Title",
      "user_visible_behavior": "Description of observable user-facing behavior",
      "status": "not_started",
      "verification": [
        "Verification step 1",
        "Verification step 2"
      ],
      "evidence": [],
      "notes": ""
    }
  ]
}
```

Valid `status` values: `not_started` | `in_progress` | `blocked` | `passing`

---

## FAQ

**Q: Application won't start?**
Verify Python 3.11+ and PySide6 are installed:
```bash
python --version
pip show PySide6
```

**Q: Workspace list is empty?**
Ensure at least one blueprint template exists under `blueprints/`, and that `workspace_registry.json` has valid JSON format.

**Q: UI doesn't auto-refresh after file changes?**
Some editors use "atomic writes" (write to temp file, then rename). The FileMonitor handles this by re-registering paths. If it still doesn't work, navigate away and back to the workspace to force a refresh.

**Q: How to migrate to another machine?**
Copy the entire `DevPilot/` directory. Note that `workspace_registry.json` stores absolute paths — after migration, you'll need to manually edit paths or re-import workspaces.
