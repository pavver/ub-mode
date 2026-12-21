#!/usr/bin/env python3
"""Check the MAP.md tree of a git repository.

Rules:
  * the root folder has a MAP.md;
  * a MAP.md is reachable: its parent folder has a MAP.md too;
  * a MAP.md lists every source file and every source subfolder of its folder;
  * every name a MAP.md lists exists in its folder;
  * a MAP.md has at most --max-lines lines, each at most --max-width characters.

A listed name is the first backticked token of a list item:
  - `parser.rs` - reads the input into tokens
  - `net/` - talks to the server

Source files are the files git tracks with a source extension, minus the
glob patterns of a `.mapignore` file at the root (one per line, # comments).
Usage: check_maps.py [--root DIR] [--max-lines N] [--max-width N] [--ext .rs,.py]
Exits 1 on any finding.
"""
import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import PurePosixPath

DEFAULT_EXT = (
    ".rs .py .js .jsx .ts .tsx .mjs .cjs .go .java .kt .kts .scala .c .h .cc .cpp .hpp .cs "
    ".swift .rb .php .lua .sh .bash .zsh .clj .cljs .cljc .ex .exs .erl .hs .ml .mli .fs "
    ".dart .vue .svelte .sql .zig .nim .r .jl .pl"
).split()
ENTRY = re.compile(r"^\s*[-*+]\s+`([^`]+)`")


def tracked_files(root):
    out = subprocess.run(
        ["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        check=True, capture_output=True, text=True,
    ).stdout
    return [p for p in out.split("\0") if p]


def read_ignore(root):
    try:
        with open(f"{root}/.mapignore", encoding="utf-8") as f:
            lines = [l.strip() for l in f]
    except FileNotFoundError:
        return []
    return [l for l in lines if l and not l.startswith("#")]


def ignored(path, patterns):
    parts = PurePosixPath(path).parts
    for pat in patterns:
        pat = pat.rstrip("/")
        if fnmatch.fnmatch(path, pat) or fnmatch.fnmatch(path, pat + "/*"):
            return True
        if "/" not in pat and any(fnmatch.fnmatch(part, pat) for part in parts):
            return True
    return False


def source_tree(files, exts, patterns):
    """Map each folder ('' is root) to the set of its direct source children."""
    children = {"": set()}
    for path in files:
        if PurePosixPath(path).suffix.lower() not in exts or ignored(path, patterns):
            continue
        parts = PurePosixPath(path).parts
        for depth in range(len(parts)):
            folder = "/".join(parts[:depth])
            child = parts[depth] + ("/" if depth < len(parts) - 1 else "")
            children.setdefault(folder, set()).add(child)
    return children


def listed_names(text):
    return {m.group(1).strip().removeprefix("./") for line in text.splitlines()
            if (m := ENTRY.match(line))}


def check_map(root, folder, text, children, exists, args):
    where = f"{folder}/MAP.md" if folder else "MAP.md"
    lines = text.splitlines()
    found = []
    if len(lines) > args.max_lines:
        found.append(f"{where}: {len(lines)} lines, limit {args.max_lines}")
    for n, line in enumerate(lines, 1):
        if len(line) > args.max_width:
            found.append(f"{where}:{n}: {len(line)} characters, limit {args.max_width}")
    names = listed_names(text)
    norm = {n.rstrip("/") for n in names}
    for child in sorted(children.get(folder, ())):
        if child.rstrip("/") not in norm:
            found.append(f"{where}: does not list `{child}`")
    for name in sorted(names):
        target = f"{folder}/{name.rstrip('/')}" if folder else name.rstrip("/")
        if not exists(target):
            found.append(f"{where}: lists `{name}`, which does not exist")
    if folder:
        parent = str(PurePosixPath(folder).parent)
        parent = "" if parent == "." else parent
        if not exists(f"{parent}/MAP.md" if parent else "MAP.md"):
            found.append(f"{where}: unreachable, its parent folder has no MAP.md")
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--max-lines", type=int, default=40)
    ap.add_argument("--max-width", type=int, default=120)
    ap.add_argument("--ext", help="comma-separated source extensions")
    args = ap.parse_args(argv)
    root = subprocess.run(["git", "-C", args.root, "rev-parse", "--show-toplevel"],
                          check=True, capture_output=True, text=True).stdout.strip()
    exts = set(args.ext.split(",")) if args.ext else set(DEFAULT_EXT)
    files = tracked_files(root)
    patterns = read_ignore(root)
    children = source_tree(files, exts, patterns)
    tracked = set(files)
    folders = {str(PurePosixPath(p).parent) for p in files}
    for f in list(folders):
        while f not in ("", "."):
            f = str(PurePosixPath(f).parent)
            folders.add(f)

    def exists(rel):
        return rel in tracked or rel in folders

    maps = sorted(p for p in files if PurePosixPath(p).name == "MAP.md")
    found = []
    if "MAP.md" not in tracked:
        found.append("MAP.md: the root folder has no map")
    for m in maps:
        folder = str(PurePosixPath(m).parent)
        folder = "" if folder == "." else folder
        with open(f"{root}/{m}", encoding="utf-8") as f:
            found += check_map(root, folder, f.read(), children, exists, args)
    unmapped = sorted(f for f in children if f and f"{f}/MAP.md" not in tracked)
    for line in found:
        print(line)
    print(f"{len(maps)} maps checked, {len(unmapped)} source folders without a map yet, "
          f"{len(found)} findings", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
