#!/usr/bin/env python3
"""Create an isolated venv; never install into global Python."""
import os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
def run(*args): subprocess.check_call(list(args), cwd=ROOT)
def main():
    if not VENV.exists(): run(sys.executable, "-m", "venv", str(VENV))
    run(str(PY), "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel")
    run(str(PY), "-m", "pip", "install", "-e", ".[dev]")
    if os.name == "nt" and input("Install optional MT5 adapter? [y/N] ").strip().lower() == "y":
        run(str(PY), "-m", "pip", "install", "-e", ".[mt5]")
    print("QET environment ready. Activate .venv and run: python -m qet.cli doctor")
if __name__ == "__main__": main()
