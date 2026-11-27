---
name: docs
description: Document a change properly - README, API reference, code comments, changelog, and architecture notes - so the next person can use and maintain it without asking. Use when asked to document code, update the README, write a changelog entry, or before opening a PR that changes public behaviour.
---

# Documenting a change

Documentation answers questions a reader will actually have. Work out who the reader is and what they are trying to do before writing anything.

## What needs updating

Go through the diff and ask, for each change:

| Change | Update |
|--------|--------|
| New or changed public function, endpoint, CLI flag, config key | Reference docs / docstring, with one runnable example |
| New setup step, dependency, environment variable | README "Getting started" and any `.env.example` |
| Behaviour a user will notice | Changelog entry under "Unreleased" |
| Breaking change | Changelog, plus migration steps: before, after, what to do |
| A non-obvious design decision | A short note in `docs/` or an ADR if the repo uses them |
| Operational impact (migration, new alert, new failure mode) | Runbook or deployment notes |

Search for stale references to anything renamed or removed (`grep` for the old name across docs, comments, and examples). Stale docs are worse than missing ones.

## Code comments

- Comment the why, the constraint, or the surprise. Never restate what the code plainly does.
- Public APIs get a docstring in the repo's existing format: what it does, parameters, return value, errors raised, and one example when usage is not obvious.
- Delete comments the change has made untrue.

## Writing rules

- Lead with what the reader needs to do or know. Background comes after, if at all.
- Every command and code example is copy-pasteable and was actually run. If it could not be run, say so.
- Use the exact names from the code. Define a term once, then keep using that term.
- Prefer a concrete example to an abstract description.
- No marketing language, no history of how the code got here, no apologies.
- Match the tone, heading style, and file layout already in the repo.

## README checklist (new projects)

1. One paragraph: what it is and who it is for.
2. Install and run, in the fewest commands that work.
3. The most common usage, with an example.
4. Configuration reference.
5. How to run tests and contribute.
6. License.

## Verify

Follow your own instructions from a clean state where practical: run the install and example commands. Check that links resolve and that referenced files exist.
