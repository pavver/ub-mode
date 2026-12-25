# ub-mode

> Fork of [unclebob/ub-mode](https://github.com/unclebob/ub-mode) that sizes the procedure to the change, adds a project map tree (`MAP.md` per source folder), Find Before You Write, Hold the Line, a read-only Review Before Done, and orders the rules by work phase.

`ub-mode` is an agent skill that enforces disciplined software engineering principles when writing or changing code. It is loosely based on portions of [@poteto](https://github.com/poteto)'s rules (`poteto-mode` / `pstack`), reduced and paired with deterministic quality-gate tools:

- **Always** — rules that hold throughout: project rules first, never discard others' changes, never weaken tests, touch only the task, never swallow errors.
1. **Size** — small, normal, large, each with its checks; re-size when the change grows.
2. **Find** — Project Map (a `MAP.md` tree) and Find Before You Write.
3. **Design** — data shape first, one decision in one place, smallest edit or a redesign, types and boundaries, rerunnable operations, one writer.
4. **Build** — TDD (with a baseline run first), Test Behavior (Not Implementation), Fix Root Causes (with Attack the Premise), and Build the Lever.
5. **Check** — gate tools (the language's own first), CRAP (`< 10`), Duplication (`< 0.8`), Mutation (with equivalent mutants capped), File Size, and Review.
6. **Finish** — Commit and Push and Clean Up; Done Means closes the skill.

The fork ships these scripts in `tools/`:

- `check_maps.py` — checks the `MAP.md` tree: a root map, every map reachable, pass-through folders (one subfolder, no source) listed as the folder or the chain, misformatted entries named, every source file and subfolder listed, every listed name exists, an intro of at most 10 lines, one line per entry, at most 120 characters a line; more than 30 entries is a warning. Unmapped subfolders are allowed, so maps can grow folder by folder. `.mapignore` at the project root excludes generated and vendored paths. `--changed` or paths limit it to the touched folders, require a map in every folder down to changed source, and print the map line of each changed file to confirm. A project may copy it and run it as a test or a pre-commit hook.
- `commit_hook.py` — a PreToolUse hook for Claude Code, Codex and Antigravity that runs `check_maps.py --changed` before each `git commit` in a repository with a root `MAP.md` (see Installation); it checks the repository each commit runs in, following `cd` and `git -C` in the command. `test_commit_hook.py` tests it: `python3 -I -m unittest discover -s tools -p "test_*.py"`.
- `make_rules.py` — writes ub-mode into a repository: `AGENTS.md` (the project rules, then these principles worded for a repository), `CLAUDE.md` = `@AGENTS.md`, and `tools/ub-mode/` (`check_maps.py`, `loc.py`, `LICENSE`). `python3 -I tools/make_rules.py REPO [PROJECT_RULES.md]`; without the rules file it keeps the project part of the existing `AGENTS.md` and refreshes the principles. It leaves a `CLAUDE.md` with other content alone and stops. `test_make_rules.py` tests it.
- `loc.py` — counts lines of code for the File Size rule, without blank lines, the header comment (license, banner, shebang) or test code (test files, `tests.rs`, and Rust `#[cfg(test)]`, `#[cfg(all(test, ...))]`, `#[cfg(any(test, ...))]` items and `#![cfg(test)]` files); counts only files git does not ignore; `--changed` limits it to the touched files and compares each with HEAD across renames, flagging only files that crossed the limit or grew above it; exits 1 above 500.

## Companion Tool Repositories

`ub-mode` relies on deterministic quality-gate tools to enforce structure, complexity, duplication, and test thoroughness. The fork prefers each language's own tools (table in `SKILL.md`, Check: `cargo llvm-cov`, `cargo mutants`, `radon`, `mutmut`, Stryker, `jscpd` …) and falls back to these where none covers a gate:

- [unclebob/crapper](https://github.com/unclebob/crapper) — Computes cyclomatic complexity, test coverage, and CRAP score per function so every function stays under the CRAP threshold (`< 10`).
- [unclebob/dryer](https://github.com/unclebob/dryer) — Detects structural code duplication so duplicate blocks (`>= 0.8` similarity) are eliminated.
- [unclebob/mutator](https://github.com/unclebob/mutator) — Runs mutation testing to expose uncovered code and surviving mutants that tests fail to catch.
- [unclebob/uml-viewer](https://github.com/unclebob/uml-viewer) — Visualizes components, coverage, CRAP, mutation scores, and dependency directions.

## Installation

Clone this repository into your agent's skills directory as `ub-mode`, so `SKILL.md` and `tools/` stay together:

```sh
git clone https://github.com/pavver/ub-mode ~/.claude/skills/ub-mode   # Claude Code
git clone https://github.com/pavver/ub-mode ~/.agents/skills/ub-mode   # Codex, OpenCode and other agents that read ~/.agents/skills
git clone https://github.com/pavver/ub-mode ~/.gemini/config/skills/ub-mode   # Antigravity (agy)
```

Then invoke `/ub-mode`, or let the agent load it before a code change.

### Enforce the map check with a hook

`tools/commit_hook.py` is a PreToolUse hook for Claude Code, Codex and Antigravity (`agy`). Before a `git commit` the agent runs, it runs `check_maps.py --changed` and blocks the commit on a finding. A repository without a root `MAP.md` is not checked, so the hook can be installed for every project.

Claude Code, in `~/.claude/settings.json` or a project's `.claude/settings.json`:

```json
{ "hooks": { "PreToolUse": [ { "matcher": "Bash",
  "hooks": [ { "type": "command", "command": "python3 -I ~/.claude/skills/ub-mode/tools/commit_hook.py" } ] } ] } }
```

Codex, in `~/.codex/hooks.json`; then open `codex`, type `/hooks` and trust it:

```json
{ "hooks": { "PreToolUse": [ {
  "hooks": [ { "type": "command", "command": "python3 -I /path/to/ub-mode/tools/commit_hook.py", "timeout": 30 } ] } ] } }
```

Antigravity, in `~/.gemini/config/hooks.json`, with the skill linked at `~/.gemini/config/skills/ub-mode`:

```json
{ "ub-mode": { "PreToolUse": [ { "matcher": "*",
  "hooks": [ { "type": "command", "command": "python3 -I /path/to/ub-mode/tools/commit_hook.py", "timeout": 30 } ] } ] } }
```

A plain git hook does the same for every committer: `python3 -I /path/to/ub-mode/tools/check_maps.py --changed` in `.git/hooks/pre-commit`.
