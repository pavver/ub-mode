# ub-mode

> Fork of [unclebob/ub-mode](https://github.com/unclebob/ub-mode) that sizes the procedure to the change, adds a project map tree (`MAP.md` per source folder), Find Before You Write, Hold the Line, a read-only Review Before Done, and orders the rules by work phase.

`ub-mode` is an agent skill that enforces disciplined software engineering principles when writing or changing code. It is loosely based on portions of [@poteto](https://github.com/poteto)'s rules (`poteto-mode` / `pstack`), reduced and paired with deterministic quality-gate tools:

1. **Size** — Size the Change (small, normal, work closes) and Hold the Line.
2. **Find** — Laziness Protocol, Project Map (a `MAP.md` tree), and Find Before You Write.
3. **Design** — Foundational Thinking, Subtract Before You Add, Redesign From First Principles, Types and Boundaries, Make Operations Idempotent, and Separate Before Serializing Shared State.
4. **Build** — Outcome-Oriented Execution, TDD, Test Behavior (Not Implementation), Fix Root Causes, Attack the Premise, and Build the Lever.
5. **Check** — Guard the Memory, [Crapper](https://github.com/unclebob/crapper) (`CRAP < 10`), [Dryer](https://github.com/unclebob/dryer) (duplication `< 0.8`), [Mutator](https://github.com/unclebob/mutator), File Size, Report What Did Not Run, and Review Before Done.
6. **Finish** — Commit and Push, Worktree Cleanup, and Report; Done Means closes the skill.

## Companion Tool Repositories

`ub-mode` relies on deterministic quality-gate tools to enforce structure, complexity, duplication, and test thoroughness:

- [unclebob/crapper](https://github.com/unclebob/crapper) — Computes cyclomatic complexity, test coverage, and CRAP score per function so every function stays under the CRAP threshold (`< 10`).
- [unclebob/dryer](https://github.com/unclebob/dryer) — Detects structural code duplication so duplicate blocks (`>= 0.8` similarity) are eliminated.
- [unclebob/mutator](https://github.com/unclebob/mutator) — Runs mutation testing to expose uncovered code and surviving mutants that tests fail to catch.
- [unclebob/uml-viewer](https://github.com/unclebob/uml-viewer) — Visualizes components, coverage, CRAP, mutation scores, and dependency directions.

## Installation

Clone this repository into your agent's skills directory as `ub-mode` (or copy `SKILL.md` there as `ub-mode/SKILL.md`) (for example `~/.grok/skills/ub-mode/SKILL.md`, `~/.claude/skills/ub-mode/SKILL.md`, or `~/.cursor/skills/ub-mode/SKILL.md`), then invoke `/ub-mode`.
