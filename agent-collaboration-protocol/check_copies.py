"""Confirm each edition carries an identical copy of agent-collaboration-protocol/cases.json.

Each edition must work after being copied on its own, so it keeps its own copy.
Run from the AgentCurve root: python3 -B agent-collaboration-protocol/check_copies.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
canonical = (ROOT / "agent-collaboration-protocol/cases.json").read_bytes()
stale = [name for name in ("editions/drive/protocol/cases.json", "editions/github/protocol/cases.json")
         if not (ROOT / name).is_file() or (ROOT / name).read_bytes() != canonical]
if stale:
    sys.exit("Copy agent-collaboration-protocol/cases.json to: " + ", ".join(stale))
print("Protocol cases identical in both editions")
