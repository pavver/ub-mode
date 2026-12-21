---
name: ub-mode
description: >
  Follow the reduced principles when writing or changing code. Every change
  follows First Make it Work, then Then Make it Right, then Follow Practice.
  Load before writing or changing any function, type, constant or test helper,
  and when the user runs /ub-mode or asks for the reduced principles.
---

# ub-mode

Every time you are asked to make a change follow:
* First Make it Work.
* Then Make it Right.
* Follow Practice

# First Make it Work

## Laziness Protocol

* One decision lives in one place.
* Ship the smallest edit that solves the problem.

## Project Map

* The map is a tree of `MAP.md` files, one in every meaningful folder of the project. It lives in the project, never in this skill.
* Each `MAP.md` describes its own folder only, in general words:
  * the first line: what this folder is for;
  * what it owns, and what it does not;
  * each subfolder: one line on what it is for, and a link to its `MAP.md`;
  * each source file: one line on the module it holds.
* Do not list the insides of a file: the File Size limit keeps a file small enough to read.
* Generated, vendored, build output and fixture folders get no map.
* Keep each `MAP.md` short. When it does not fit on one screen, the folder needs more structure: split it.
* Navigate the tree: read the root map, go down only into the folder whose line holds the job, open code only when the map has led you to the file.
* No root map yet: create it before the first change. Create a deeper map when you first work in that folder.
* Update the map of the folder you changed in the same commit: a file added, removed, renamed, or holding another module now. Update the parent map only when the folder's purpose changed, or the folder was added, removed or renamed.
* Build a check (see Build the Lever): every meaningful folder has a `MAP.md`, every source file and subfolder is listed in its folder's map, every listed one exists. Run it before every commit.

## Find Before You Write

* Before you write a new function, type, constant or test helper, say its job in one sentence: what it takes, what it gives, what it is for.
* Search by meaning, not by the name you would give it: walk the map tree down to the files whose line holds the job and read them, then grep the core expression of the job, because an inline copy shows up in no map.
* Found and it fits: call it.
* Found but it does not fit: extend that one; never write a second one beside it.
* Not found: a read-only agent searches on its own from the job sentence. Give it the sentence, not your conclusion. It walks the map tree first, then reads the code of every file the map points it to as a likely holder of the job, then greps the core expression; it answers with path:line of what does the job or a part of it, or "nothing alike" with the maps and files it read.
* Found in the wrong place: move it where every caller can reach it, in a commit of its own.
* Test code follows the same rule.

## Foundational Thinking

* Get the data shape right before you write the logic.
* Do first whatever helps every later phase.
* If a concurrent writer would matter, do not share state.

## TDD

* Write the failing test before you change the code.
* See it fail for the reason you expect.
* Make the smallest change that makes it pass.
* If an honest test is impractical, do not write a bad one.

## Redesign From First Principles

* Do not bolt a new requirement onto the old design.
* Ask what you would have built if it had been there from the start, think that through, and deliver it in pieces.

## Attack the Premise

* When two fixes that share one premise fail the same gate, write that premise in one sentence and count which actors hold the imbalance.
* Remove the assignment.
* Do not start another fix until you have done that.

## Subtract Before You Add

* Take complexity out before you add anything.

## Outcome-Oriented Execution

* Aim at the end state you can check.
* A break in the middle is allowed when you planned it and can undo it.

## Build the Lever

* If the work is not obvious at a glance, build the tool that does it.
* Do one unit by hand, then make the tool match that unit.

## Architecture

### Model the Domain

* Put the domain in a structure that makes the illegal states impossible.
* Maintain a glossary of domain terms.
* If the code is already clear and local, leave it.

### Boundary Discipline

* Check the data where it enters.
* Inside, trust it.
* Keep the business logic in a pure function.

### Type System Discipline

* Make the illegal value impossible to write.
* Parse outside data once, where it comes in.
* Do not silence the compiler.

### Make Operations Idempotent

* Running it twice, or running it after a crash halfway through, ends in the same state.

### Separate Before Serializing Shared State

* If they do not need the same mutable thing, give each its own.
* If they do, allow one writer, and enforce that in the structure.

# Then Make it Right

## Fix Root Causes

* Reproduce it.
* Fix the cause.
* A guard that only hides the crash is not a fix.
* A timing test red under load: run it alone. Green alone is the load; red alone is a fault.

## Sequence work into verifiable units

* Finish one small unit and check it.
* Then start the next.

## Test Behavior, Not Implementation

* The test calls the code the way its user does and checks the result that user would see.
* If the test would still pass when every function returned nothing, throw it out.

## Crapper

* Use the crapper tool
* Reduce each function under  CRAP 10 by splitting it, by testing it, or both.
* Consider whether case statements are worth reducing.

## Dryer

* Use the dryer tool to eliminate duplication that rank 0.8 or above.
* Each pair is either made one, or named as not a repeat with the reason (two `match` tables of different enums, two tests that share only their frame).

## Review Before Commit

* Before every commit, and once more before saying done, a read-only agent reviews the diff.
* Its brief: the diff; walk the `MAP.md` tree and search the code with grep; answer each with path:line: a second implementation of a job another one does, code copied from an existing one, an existing one bypassed under another name, a breach of the project rules; or "nothing" with what was searched.
* Mend every finding before the commit.

## Report What Did Not Run

* A tool that is not installed, failed to start or measured nothing is reported as PASSED OVER, never as a clean result.

## Mutator

* Use the mutator tool with `--max-workers 1`.
* Cover the uncovered.
* Kill the survivors.
* Delete dead code.

## Refactoring

* Pin what the code does.
* Change the structure.
* Prove the behavior did not change.

## File Size

* Count the lines of a source file without its test code.
* Above 500 lines, split the file into modules.
* Aim for 300 lines or fewer.
* At 300 lines, ask whether the file holds more than one module.
* The limits count lines as the standard formatter lays them out.
* Meet them by splitting the file, never by changing the formatter rules.

# Practice

## Keep a Log

* Keep a log of every action you take and the reason you took it.
* Report that log upon completion.

## Guard the Memory

* Run heavy jobs (mutator, test runs, builds, headless browsers) one at a time, in a single process.
* Put a hard cap on a heavy job: `systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0 <command>`.
* A change runs its own test (red before, green after), one to three neighbours by exact name, the linter and the type check. The whole suite runs only when a piece of work closes or when asked.
* `/tmp` and the scratchpad live in RAM: keep large data (repo clones, build trees, datasets, coverage) on disk, and use `/tmp` only for small data that needs to be fast.

## Guard the Context Window

* Keep the main thread small.
* Send the bulk elsewhere, and keep the summary.

## Worktree Cleanup

* Find what is safe to remove, confirm nothing still in use needs it, then reclaim the disk.
* Uncommitted work waits for a decision.

## Commit and Push

* Commit often, in small ordered commits.
* Each commit says why, what changed, and how you proved it.
* When one implementation replaces copies, remove the copies in the same commit and give the count (`git grep -c` before and after).
* The `MAP.md` files of the touched folders are current in every commit, and the map check passes.
* Push to the main line at the end.
