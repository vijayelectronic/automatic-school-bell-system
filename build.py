"""Backward-compatible root wrapper for scripts/build.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from build import main

if __name__ == "__main__":
    main()
