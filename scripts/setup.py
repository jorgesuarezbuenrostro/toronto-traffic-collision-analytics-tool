#!/usr/bin/env python3
"""Minimal setup helper for running tests.

This script installs requirements and ensures the test directory exists.
Use it as the starting point for future TDD workflows.

Usage:
    python scripts/setup.py
"""

import subprocess
import sys
from pathlib import Path


def run(cmd: str) -> bool:
    print(f"> {cmd}")
    result = subprocess.run(cmd, shell=True)
    return result.returncode == 0


def main() -> int:
    root = Path(__file__).parent.parent

    print("Setting up pytest environment...\n")

    if not run("pip install -r requirements.txt"):
        print("Failed to install dependencies.")
        return 1

    (root / "test").mkdir(exist_ok=True)

    print("\nSetup complete.")
    print("Run tests with: pytest test/")

    return 0


if __name__ == "__main__":
    sys.exit(main())
