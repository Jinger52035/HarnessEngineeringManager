"""DevPilot application launcher."""
import sys
from pathlib import Path

# Ensure the project root is on the module path
sys.path.insert(0, str(Path(__file__).parent))

from core.application import bootstrap

if __name__ == "__main__":
    bootstrap()
