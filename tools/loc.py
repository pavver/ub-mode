#!/usr/bin/env python3
"""Count the lines of code of source files for the File Size rule.

Counted: every non-blank line, comments inside the code included.
Not counted:
  * blank lines;
  * the header: the comment lines (license, file banner, shebang) before the first line of code;
  * test code: whole test files (tests/, test/, __tests__/ and spec/ folders, tests.rs,
    test_*.py, *_test.py, *_test.go, *.test.*, *.spec.*), and in Rust the item that
    follows #[cfg(test)].
Lines are counted as they are in the file: format the files you changed first.

Usage: loc.py [--warn 300] [--limit 500] [--all] [--changed] [PATH ...]
  PATH: files or folders; default: the current folder. Only files git tracks or sees as
  untracked and not ignored are counted. --changed: only the files changed against HEAD.
Prints the files at or above --warn (every file with --all), largest first.
Exits 1 when a file is above --limit, 2 outside a git repository.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

LINE_COMMENT = {
    ".py": ("#",), ".sh": ("#",), ".bash": ("#",), ".zsh": ("#",), ".rb": ("#",),
    ".r": ("#",), ".jl": ("#",), ".pl": ("#",), ".ex": ("#",), ".exs": ("#",),
    ".lua": ("--",), ".sql": ("--",), ".hs": ("--",),
    ".clj": (";",), ".cljs": (";",), ".cljc": (";",), ".erl": ("%",),
}
C_LIKE = ".rs .js .jsx .ts .tsx .mjs .cjs .go .java .kt .kts .scala .c .h .cc .cpp .hpp .cs " \
         ".swift .php .dart .vue .svelte .zig .fs .ml .mli .nim".split()
SOURCE = set(C_LIKE) | set(LINE_COMMENT)
TEST_FILE = re.compile(r"(^test_.*\.py$|_test\.(py|go)$|\.(test|spec)\.[^.]+$|^tests\.rs$)")
TEST_DIRS = {"tests", "test", "__tests__", "spec"}


def is_test_file(path):
    p = PurePosixPath(path)
    return bool(TEST_FILE.search(p.name)) or any(part in TEST_DIRS for part in p.parts[:-1])


def comment_markers(suffix):
    if suffix in LINE_COMMENT:
        return LINE_COMMENT[suffix], None
    return ("//",), ("/*", "*/")


def strip_header(lines, suffix):
    """Index of the first line of code after the leading comments and blanks."""
    line_marks, block = comment_markers(suffix)
    i, in_block = 0, False
    while i < len(lines):
        s = lines[i].strip()
        if in_block:
            in_block = block[1] not in s
            if not in_block and s.split(block[1], 1)[1].strip():
                return i
        elif not s or (i == 0 and s.startswith("#!") and not s.startswith("#![")) \
                or s.startswith(line_marks):
            pass
        elif block and s.startswith(block[0]):
            rest = s[len(block[0]):]
            if block[1] in rest and rest.split(block[1], 1)[1].strip():
                return i  # code follows the comment on the same line
            in_block = block[1] not in rest
        elif suffix == ".py" and s[:3] in ('"""', "'''"):
            q = s[:3]
            if s.count(q) < 2:
                i += 1
                while i < len(lines) and q not in lines[i]:
                    i += 1
        else:
            return i
        i += 1
    return i


def code_only(line):
    """The line without string literals and a trailing // comment, for brace counting."""
    line = re.sub(r'"(\\.|[^"\\])*"', '""', line)
    line = re.sub(r"'(\\.|[^'\\])'", "''", line)
    return line.split("//", 1)[0]


def rust_test_lines(lines, start):
    """Indexes of the lines that belong to items marked #[cfg(test)]."""
    skip, i = set(), start
    while i < len(lines):
        if re.match(r"\s*#\[cfg\(test\)\]", lines[i]):
            j, depth, opened = i, 0, False
            while j < len(lines):
                code = code_only(lines[j])
                depth += code.count("{") - code.count("}")
                opened = opened or "{" in code
                skip.add(j)
                if (opened and depth <= 0) or (not opened and code.rstrip().endswith(";")):
                    break
                j += 1
            i = j
        i += 1
    return skip


def count(path):
    suffix = PurePosixPath(path).suffix.lower()
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    start = strip_header(lines, suffix)
    skip = rust_test_lines(lines, start) if suffix == ".rs" else set()
    return sum(1 for i in range(start, len(lines)) if lines[i].strip() and i not in skip)


def git_files(command, *args):
    out = subprocess.run(["git", command, "-z", *args], check=True,
                         capture_output=True, text=True).stdout
    return [p for p in out.split("\0") if p]


def source_files(paths, changed):
    if changed:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True,
                             capture_output=True, text=True).stdout.strip()
        rel = [os.path.relpath(os.path.join(top, p)) for p in git_files("diff", "--name-only", "HEAD")]
        files = rel + git_files("ls-files", "--others", "--exclude-standard")
    else:
        files = git_files("ls-files", "--cached", "--others", "--exclude-standard", "--", *paths)
    return [f for f in files if os.path.isfile(f)
            and PurePosixPath(f).suffix.lower() in SOURCE and not is_test_file(f)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--warn", type=int, default=300)
    ap.add_argument("--limit", type=int, default=500)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--changed", action="store_true")
    args = ap.parse_args(argv)
    try:
        files = source_files(args.paths, args.changed)
    except subprocess.CalledProcessError:
        print("loc: not inside a git repository", file=sys.stderr)
        return 2
    counts = sorted(((count(f), f) for f in files), reverse=True)
    over = 0
    for n, f in counts:
        if args.all or n >= args.warn:
            mark = "OVER" if n > args.limit else ("warn" if n >= args.warn else "")
            print(f"{n:6} {mark:4} {f}")
        over += n > args.limit
    print(f"{len(counts)} files, {over} above {args.limit}", file=sys.stderr)
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
