"""Smoke tests: do the programs run end to end without crashing?"""
import subprocess
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "code" / "app.py"


def test_app_runs_from_committed_output():
    at = AppTest.from_file(str(APP)).run(timeout=30)
    assert not at.exception


def test_run_help():
    result = subprocess.run([sys.executable, "code/run.py", "--help"], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr