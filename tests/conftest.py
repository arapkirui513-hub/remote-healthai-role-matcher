"""Shared setup. The tests never touch the network or Google Sheets:
job-board responses are faked, and CSV outputs go to a temporary folder."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
