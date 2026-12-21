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

# Size

## Size the Change

* Small: one file, no new public item, no new file. Read the map, grep the job, run its own test, review your own diff against the Review list. No subagents, no gates.
* Normal: everything below, with the gates on the touched files only.
* Work closes (a feature is done, or the user asks): the whole suite and the gates over the project.

## Hold the Line

* Project rules (CLAUDE.md) win over this skill.
* A requirement with two readings: ask.
* Never weaken, skip or delete a failing test to get green; never edit the expected value to match the output.
* Touch only what the task needs. A problem you find elsewhere is reported to the user, not fixed.
* Read the signature of an API before you call it; do not guess.
* A TODO, a stub or `unimplemented!` does not count as done.
* Follow the repo's existing style, error handling and dependencies.
* Add no dependency without the user's agreement.

# Find

## Laziness Protocol

* One decision lives in one place.
* Ship the smallest edit that solves the problem when the requirement fits the design; redesign when it does not.

## Project Map

* The map is a tree of `MAP.md` files in the project. It lives in the project, never in this skill.
* A folder needs a map when it holds source files or source subfolders. Generated, vendored, build output and fixture folders get no map.
* Each `MAP.md` describes its own folder only, in general words:
  * the first line: what this folder is for;
  * what it owns, and what it does not;
  * each subfolder: one line on what it is for, and a link to its `MAP.md`, or `(no map yet)`;
  * each source file: one line on the module it holds.
* The root `MAP.md` also holds the glossary of domain terms.
* Do not list the insides of a file: the File Size limit keeps a file small enough to read.
* Keep each `MAP.md` short. When it does not fit on one screen, the folder needs more structure: split it.
* Navigate the tree: read the root map, go down only into the folder whose line holds the job, open code only when the map has led you to the file.
* No root map yet: create it before the first change. Create a deeper map when you first work in that folder.
* In a repo you do not own, ask before adding maps.
* Update the map of the folder you changed in the same commit: a file added, removed, renamed, or holding another module now. Update the parent map only when the folder's purpose changed, or the folder was added, removed or renamed.
* When a change moves a job between files, update both lines.
* When a map line led you wrong, fix that line in the same change.
* Build a check: a mapped folder lists every source file and subfolder; every listed path exists. Run it before every commit.

## Find Before You Write

* Before you write a new function, type, constant or test helper, say its job in one sentence: what it takes, what it gives, what it is for.
* Search by meaning, not by the name you would give it: walk the map tree down to the files whose line holds the job and read them, then grep the core expression of the job, because an inline copy shows up in no map.
* Found and it fits: call it.
* Found but it does not fit: extend that one; never write a second one beside it.
* Not found: a read-only agent searches on its own from the job sentence. Give it the sentence, not your conclusion. It walks the map tree first, then reads the code of every file the map points it to as a likely holder of the job, then greps the core expression; it answers with path:line of what does the job or a part of it, or "nothing alike" with the maps and files it read.
* Found in the wrong place: move it where every caller can reach it, in a commit of its own.
* Test code follows the same rule.

# Design

## Foundational Thinking

* Get the data shape right before you write the logic.
* Do first whatever helps every later phase.

## Subtract Before You Add

* Take complexity out before you add anything.

## Redesign From First Principles

* Do not bolt a new requirement onto the old design.
* Ask what you would have built if it had been there from the start, think that through, and deliver it in pieces.

## Types and Boundaries

* Shape the domain so illegal states cannot be written.
* Parse outside data once, where it enters; inside, trust it.
* Keep the business logic in a pure function.
* Do not silence the compiler.
* If the code is already clear and local, leave it.

## Make Operations Idempotent

* Running it twice, or running it after a crash halfway through, ends in the same state.

## Separate Before Serializing Shared State

* If they do not need the same mutable thing, give each its own.
* If they do, allow one writer, and enforce that in the structure.

# Build

## Outcome-Oriented Execution

* Aim at a checkable end state; reach it in small units, each checked before the next.
* A break in the middle is allowed when you planned it and can undo it.

## TDD

* Write the failing test before you change the code.
* See it fail for the reason you expect.
* Make the smallest change that makes it pass.
* If an honest test is impractical, do not write a bad one.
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

## Guard the Memory

* Run heavy jobs (mutator, test runs, builds, headless browsers) one at a time, in a single process.
* Cap a heavy job's memory with what the platform offers.
* A change runs its own test (red before, green after), one to three neighbours by exact name, the linter and the type check. The whole suite runs only when work closes or when asked.

## Crapper

* Run the crapper tool on the touched files.
* Reduce each function under CRAP 10 by splitting it, by testing it, or both.
* A flat `match` that only maps one value to another may stay above CRAP 10; say so in the report.

## Dryer

* Run the dryer tool on the touched files; eliminate duplication that ranks 0.8 or above.
* Each pair is either made one, or named as not a repeat with the reason (two `match` tables of different enums, two tests that share only their frame).

## Mutator

* Run the mutator tool on the touched files, one worker at a time.
* Kill the survivors in code you changed; report the others.
* Delete dead code only when nothing inside or outside the project can reach it.

## File Size

* Count the lines of a source file without its test code.
* Above 500 lines, split the file into modules.
* Aim for 300 lines or fewer.
* At 300 lines, ask whether the file holds more than one module.
* The limits count lines as the standard formatter lays them out.
* Meet them by splitting the file, never by changing the formatter rules.

## Report What Did Not Run

* A tool that is not installed, failed to start or measured nothing is reported as PASSED OVER, never as a clean result.

## Review Before Done

* Once per unit of work, before saying done, a read-only agent reviews the whole diff. A small change: review your own diff against the same list.
* Its brief: the diff; walk the `MAP.md` tree and search the code with grep; answer each with path:line: a second implementation of a job another one does, code copied from an existing one, an existing one bypassed under another name, a breach of the project rules; or "nothing" with what was searched.
* Mend every finding before the commit.

# Finish

## Commit and Push

* Commit often, in small ordered commits.
* Each commit says why, what changed, and how you proved it.
* When one implementation replaces copies, remove the copies in the same commit and give the count (`git grep -c` before and after).
* The `MAP.md` files of the touched folders are current in every commit, and the map check passes.
* Push only when the user asks; never to the main line without their say.

## Worktree Cleanup

* Find what is safe to remove, confirm nothing still in use needs it, then reclaim the disk.
* Uncommitted work waits for a decision.

## Report

* At the end, report what changed, why, how it was proved, what was PASSED OVER, and the problems found outside the task.

# Throughout

## Guard the Context Window

* Keep the main thread small.
* Send the bulk elsewhere, and keep the summary.

# Done Means

* The new test failed first and passes now; its neighbours, the linter and the type check pass.
* No job is done in two places; the copies replaced are gone and counted.
* The gates of the change's size passed, or are reported as PASSED OVER.
* The `MAP.md` files of the touched folders are true and the map check passes.
* The report says what changed, why, how it was proved, and what was found outside the task.
