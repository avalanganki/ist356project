# tests/conftest.py: adds code/ to the import path so tests can import delay.py by name.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "code"))