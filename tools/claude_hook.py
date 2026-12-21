#!/usr/bin/env python3
"""Claude Code PreToolUse hook: run the map check before a `git commit`.

Reads the hook event (JSON) on stdin. When the Bash command is a `git commit`, runs
check_maps.py --changed from the folder of this script, in the command's working folder.
A finding blocks the commit (exit 2) and its text goes back to the agent; anything else
passes (exit 0). loc.py is not enforced here: the skill lets a size finding stand when
the report names its reason.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMMIT = re.compile(r"(^|[;&|]\s*|\s)git(\s+-C\s+\S+)?\s+commit\b")


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    command = (event.get("tool_input") or {}).get("command", "")
    if not COMMIT.search(command):
        return 0
    cwd = event.get("cwd") or os.getcwd()
    run = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check_maps.py"), "--changed"],
                         cwd=cwd, capture_output=True, text=True)
    if run.returncode == 1:
        print(f"ub-mode map check failed; fix the maps, then commit:\n{run.stdout}{run.stderr}",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
