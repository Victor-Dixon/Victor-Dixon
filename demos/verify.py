"""Run all portfolio tests, or select individual offline editions."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COMMANDS = {
    "tradingrobotplug": ((sys.executable, "test_demo.py"),),
    "pixelscape": ((sys.executable, "tests/run.py"),),
    "swarmoffice": ((sys.executable, "test_demo.py"),),
    "socialmediamanager": ((sys.executable, "test_demo.py"),),
    "metuber": (("node", "tests/metuber_filter_registry_check.js"),
                ("node", "--test", "tests/canvas_check.js")),
    "github-architect-bot": ((sys.executable, "test_demo.py"),),
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", action="append", choices=COMMANDS,
                        help="Run a specific edition (repeat to select more).")
    parser.add_argument("--list", action="store_true",
                        help="List available editions without running tests.")
    args = parser.parse_args(argv)
    if args.list:
        if args.edition:
            parser.error("--list cannot be combined with --edition")
        print("\n".join(COMMANDS))
        return 0

    selected = list(dict.fromkeys(args.edition or COMMANDS))
    for folder in selected:
        for cmd in COMMANDS[folder]:
            print(f"=== {folder}: {' '.join(cmd)} ===", flush=True)
            try:
                subprocess.run(cmd, cwd=ROOT / folder, check=True,
                               env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
            except FileNotFoundError as exc:
                print(f"{folder}: missing executable or directory: {exc}", file=sys.stderr)
                return 1
            except subprocess.CalledProcessError as exc:
                print(f"{folder}: check failed (exit {exc.returncode})", file=sys.stderr)
                return 1
    print(f"All {len(selected)} selected edition test suites passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
