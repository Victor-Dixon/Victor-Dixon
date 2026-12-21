"""Run the released editions' tests, stopping on the first failure."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
commands = [
    ("tradingrobotplug", [sys.executable, "test_demo.py"]),
    ("pixelscape", [sys.executable, "tests/run.py"]),
    ("swarmoffice", [sys.executable, "test_demo.py"]),
    ("socialmediamanager", [sys.executable, "test_demo.py"]),
    ("metuber", ["node", "tests/metuber_filter_registry_check.js"]),
    ("metuber", ["node", "--test", "tests/canvas_check.js"]),
    ("github-architect-bot", [sys.executable, "test_demo.py"]),
]
for folder, cmd in commands:
    print(f"=== {folder}: {' '.join(cmd)} ===", flush=True)
    subprocess.run(cmd, cwd=ROOT / folder, check=True,
                   env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
print("All six edition test suites passed.")
