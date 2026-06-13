#!/usr/bin/env python
"""
Streamlit entry point script for RoadVoice.
Run this script from anywhere to start the Streamlit app correctly.
"""
import os
import subprocess
import sys
from pathlib import Path

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).resolve().parent
ROADVOICE_DIR = SCRIPT_DIR / "roadvoice"

# Run streamlit from the roadvoice directory
result = subprocess.run(
    [sys.executable, "-m", "streamlit", "run", "app.py"],
    cwd=ROADVOICE_DIR,
    env={**dict(os.environ), "PYTHONPATH": str(ROADVOICE_DIR)},
)
sys.exit(result.returncode)
