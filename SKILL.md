---
name: ub-mode
description: >
  Follow the reduced principles when writing or changing code. Every change
  goes Size, Find, Design, Build, Check, Finish, and ends at Done Means.
  Load before writing or changing any function, type, constant or test helper,
  and when the user runs /ub-mode or asks for the reduced principles.
---

# ub-mode

Every change goes through these phases in order: Size, Find, Design, Build, Check, Finish. Done Means at the end says when it is done.

The scripts named here live in `tools/` beside this file: `<skill>/tools/check_maps.py` and `<skill>/tools/loc.py`.

# Size

## Size the Change

* Small: one source file and its test, no new public item, no new file.
  Checks: its own test, the linter, the type check, the formatter; review your own diff against the Review list. No subagents, no gates.
* Normal: anything bigger.
  Checks: the tests of the touched crate or package; crapper and dryer on the code you changed; File Size; one review agent.
* Work closes (a feature is done, or the user asks): the whole suite, every gate over the project, and the mutator.

## Hold the Line

* Project rules (CLAUDE.md, AGENTS.md) win over this skill.
* A requirement with two readings: ask.
* Never weaken, skip or delete a failing test to get green; never edit the expected value to match the output.
* Touch only what the task needs. A problem you find elsewhere is reported to the user, not fixed.
* Gates, subtraction and redesign apply to code you wrote or changed. A breach that was already there in code you only touched: report it; fix it only if your change made it worse. A redesign that reaches past the task's files: propose it first.
* Before you change a signature, find every caller.
* Read the signature of an API before you call it; do not guess.
* A TODO, a stub, `todo!` or `unimplemented!` does not count as done.
* Follow the repo's existing style, error handling and dependencies.
* Add no dependency without the user's agreement.
* Update the docs your change makes false.
* Behavior a user sees outside the tests (CLI, UI): run it once.
* Keep the main thread small: send bulky reading to an agent, keep its summary.

# Find

## Project Map

* The map is a tree of `MAP.md` files in the project. It lives in the project, never in this skill.
* A folder needs a map when it holds source files or source subfolders. Generated, vendored, build output and fixture folders get no map; list them in `.mapignore` at the root.
* Each `MAP.md` describes its own folder only, in general words:
  * the first line: what this folder is for;
  * what it owns, and what it does not;
  * each subfolder as a list item: `` - `name/` - what it is for ``;
  * each source file as a list item: `` - `name.rs` - the module it holds ``.
* Do not list the insides of a file: the File Size limit keeps a file small enough to read.
* At most 40 lines of at most 120 characters. When it does not fit, the folder needs more structure: split it.
* Navigate the tree: read the root map, go down only into the folder whose line holds the job, open code when the map has led you to the file.
* When the task or an error names the file, go there; the map is for finding where a job lives.
* No root map yet: create it in a commit of its own before the first change, never inside a Small change. Create a deeper map when you first work in that folder.
* Update the map of the folder you changed in the same commit: a file added, removed, renamed, or holding another module now. Update the parent map only when the folder's purpose changed, or the folder was added, removed or renamed.
* When a change moves a job between files, update both lines.
* When a map line led you wrong, fix that line in the same change.
* `python3 <skill>/tools/check_maps.py` checks the tree: a root map; every map reachable from the root; every source file and subfolder listed; every listed name exists; the size limits. Unmapped subfolders are allowed. The project may copy it and run it as a test or a pre-commit hook.

## Find Before You Write

* Before you write a new function, type, constant or test helper, say its job in one sentence: what it takes, what it gives, what it is for.
* Search by meaning, not by the name you would give it: walk the map tree down to the files whose line holds the job and read them, then grep the core expression of the job, because an inline copy shows up in no map.
* Found and it fits: call it.
* Found but it does not fit: extend that one; never write a second one beside it.
* Not found, and the new item is public or crosses a module: a read-only agent searches on its own from the job sentence. Give it the sentence, not your conclusion. It walks the map tree first, then reads the code of every file the map points it to as a likely holder of the job, then greps the core expression; it answers with path:line of what does the job or a part of it, or "nothing alike" with the maps and files it read.
* Not found, and it is a private helper split out of your own function: the grep is enough.
* Found in the wrong place: move it where every caller can reach it, in a commit of its own.
* Test code follows the same rule.

# Design

* Get the data shape right before you write the logic.
* One decision lives in one place.
* Take complexity out before you add anything.
* When the requirement fits the design, ship the smallest edit that solves it. When it does not, do not bolt it on: build what you would have built if it had been there from the start, and deliver it in pieces (scope: Hold the Line).
* Shape the domain so illegal states cannot be written.
* Parse outside data once, where it enters; inside, trust it.
* Keep the business logic in a pure function.
* Do not silence the compiler.
* If the code is already clear and local, leave it.
* Running an operation twice, or after a crash halfway through, ends in the same state.
* If two actors do not need the same mutable thing, give each its own. If they do, allow one writer, and enforce that in the structure.

# Build

## Outcome-Oriented Execution

* Aim at a checkable end state; reach it in small units, each checked before the next.
* A break in the middle is allowed when you planned it and can undo it.

## TDD

* Write the failing test before you change the code.
* See it fail for the reason you expect.
* Make the smallest change that makes it pass.
* If an honest test is impractical, do not write a bad one: say so in the report.
* Refactor only under green tests that pin the behavior, and prove the behavior did not change.

## Test Behavior, Not Implementation

* The test calls the code the way its user does and checks the result that user would see.
* If the test would still pass when every function returned nothing, throw it out.

## Fix Root Causes

* Reproduce it.
* Fix the cause.
* A guard that only hides the crash is not a fix.
* A timing test red under load: run it alone. Green alone is the load; red alone is a fault.

## Attack the Premise

* Two fixes on one premise failed the same gate: write the premise in one sentence, find what makes it false, and change the design there.
* No third fix on that premise.

## Build the Lever

* When the same edit repeats over five or more places, do one by hand, then script the rest to match it.

# Check

Run the checks of the change's size (Size the Change). Gate commands come from the project rules; a gate with no command or no tool for the language is PASSED OVER.

## Guard the Memory

* Never run two heavy jobs (builds, test runs, mutator, headless browsers) at once.

## Crapper

* Reduce each function under CRAP 10 by splitting it, by testing it, or both.
* A flat `match` that only maps one value to another may stay above CRAP 10; say so in the report.

## Dryer

* Eliminate duplication that ranks 0.8 or above.
* Each pair is either made one, or named as not a repeat with the reason (two `match` tables of different enums, two tests that share only their frame).

## Mutator

* One worker at a time.
* Kill the survivors in code you changed; report the others.
* Delete dead code only when nothing inside or outside the project can reach it.

## File Size

* `python3 <skill>/tools/loc.py [paths]` counts the lines of code: no blank lines, no header comment (license, banner, shebang), no test code.
* Run the project's formatter first; never change the formatter rules to meet the limits.
* Above 500 lines, split the file into modules.
* Aim for 300 lines or fewer. At 300 lines, ask whether the file holds more than one module.

## Report What Did Not Run

* A tool that is not installed, failed to start or measured nothing is reported as PASSED OVER, never as a clean result.

## Review

* Small change: review your own diff against the list below. Normal: once per unit of work, before saying done, a read-only agent reviews the whole diff.
* Its brief: the diff; walk the `MAP.md` tree and search the code with grep; answer each with path:line:
  * a second implementation of a job another one does, code copied from an existing one, an existing one bypassed under another name;
  * a weakened or deleted test, an edit outside the task, an error path dropped;
  * a touched file whose map line no longer says what it holds;
  * a breach of the project rules;
  * or "nothing", with what was searched.
* Mend every finding before the commit.

# Finish

## Commit and Push

* Commit when the user's workflow allows, in small ordered commits.
* Each commit says why, what changed, and how you proved it.
* When one implementation replaces copies, remove the copies in the same commit and give the count (`git grep -c` before and after).
* Push only when the user asks; never to the main line without their say.

## Clean Up

* Remove only the worktrees and branches you created, after their work is committed.
* Uncommitted work waits for a decision.

## Report

* Say what changed, why, how it was proved, what was PASSED OVER, and the problems found outside the task.

# Done Means

* A behavior change: its test failed first and passes now. A refactor: the tests that pinned it pass before and after. No honest test: the report says so.
* The checks of the change's size passed, or are reported as PASSED OVER.
* No job is done in two places; the copies replaced are gone and counted.
* The `MAP.md` files of the touched folders are true, and `check_maps.py` passes.
* No source file is above 500 lines by `loc.py`.
* The report is given.
