"""Run from any directory. Give an optional result workbook path to check it."""

import sys
from pathlib import Path
from subprocess import run

folder = Path(__file__).resolve().parent
for script in ["solve", "validate", "tables", "margins", "stress", "figures", "diagnostics"]:
    run([sys.executable, str(folder / (script + ".py"))], check=True)
if len(sys.argv) > 1:
    run([sys.executable, str(folder / "check_workbook.py"), sys.argv[1]], check=True)
