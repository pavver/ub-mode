#!/usr/bin/env python3
"""PreToolUse hook for Claude Code, Codex and Antigravity: run the map check before `git commit`.

Reads the hook event (JSON) on stdin and finds the shell command in it:
  * Claude Code, Codex: tool_input.command (a string or a list), cwd;
  * Antigravity (agy): toolCall.args.CommandLine, cwd or workspacePaths[0].
When the command is a `git commit` in a repository that keeps a root MAP.md, it runs
check_maps.py --changed from the folder of this script. A finding blocks the command:
  * Claude Code, Codex: exit 2, the findings on stderr;
  * Antigravity: {"decision": "deny", "reason": ...} on stdout.
Anything else passes. A repository without a root MAP.md is not checked, so the hook can
be installed for every project. loc.py is not enforced: the skill lets a size finding
stand when the report names its reason.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMMIT = re.compile(r"(^|[;&|(]\s*|\s)git(\s+-C\s+\S+)?\s+commit\b")


def shell_command(event):
    """The shell command and its folder, and whether the event comes from Antigravity."""
    call = event.get("toolCall")
    if isinstance(call, dict):
        args = call.get("args") or {}
        paths = event.get("workspacePaths") or [None]
        return str(args.get("CommandLine") or ""), args.get("Cwd") or event.get("cwd") or paths[0], True
    command = (event.get("tool_input") or {}).get("command", "")
    if isinstance(command, list):
        command = " ".join(map(str, command))
    return str(command), event.get("cwd"), False


def repo_root(cwd):
    run = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd,
                         capture_output=True, text=True)
    return run.stdout.strip() if run.returncode == 0 else None


def findings(cwd):
    """The map check's output when it fails in a repository that keeps maps, else None."""
    root = repo_root(cwd)
    if not root or not os.path.exists(os.path.join(root, "MAP.md")):
        return None
    run = subprocess.run([sys.executable, "-I", os.path.join(HERE, "check_maps.py"), "--changed"],
                         cwd=cwd, capture_output=True, text=True)
    return f"{run.stdout}{run.stderr}" if run.returncode == 1 else None


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    command, cwd, antigravity = shell_command(event)
    if not COMMIT.search(command):
        if antigravity:
            print("{}")
        return 0
    cwd = cwd if cwd and os.path.isdir(cwd) else os.getcwd()
    found = findings(cwd)
    reason = f"ub-mode map check failed; fix the maps, then commit:\n{found}" if found else None
    if antigravity:
        print(json.dumps({"decision": "deny", "reason": reason} if reason else {}))
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
