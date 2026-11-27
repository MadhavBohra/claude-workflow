---
name: clean-code
description: Review changed code for clarity, simplicity, and maintainability, then fix what is found - naming, duplication, dead code, over-engineering, error handling, and consistency with the surrounding codebase. Use when asked to clean up, refactor, simplify, or polish code, or before a PR.
argument-hint: "[path or base branch]"
---

# Clean-code pass

Scope is the current diff unless the user names something else. Behaviour must not change; if a cleanup would change behaviour, raise it instead of doing it.

## Procedure

1. Get the diff (`git diff <base>...HEAD` plus uncommitted changes). Read each changed file in full, not just the hunks, and look at one or two neighbouring files to learn the local conventions.
2. Make sure tests pass before touching anything, so a later failure is attributable.
3. Work through the checklist. Fix clear problems directly; list judgment calls for the user.
4. Re-run tests, linter, and formatter. Report what changed and why.

## Checklist

**Fits the codebase**
- Uses existing helpers, types, and patterns instead of new parallel ones. Search before accepting a new utility.
- Naming, file placement, error style, and logging match the neighbours.

**Simple**
- No abstraction with a single user, no configuration nobody asked for, no handling of cases that cannot occur.
- Functions do one thing. Deep nesting is flattened with early returns.
- The straightforward version was considered before the clever one.

**Readable**
- Names say what a thing is or does; no abbreviations a newcomer would have to look up; booleans read as predicates.
- No magic numbers or strings repeated across the diff.
- Comments explain why. Commented-out code, stale TODOs, and debug output are removed.

**Correct at the edges**
- Errors are handled where something useful can be done, and otherwise propagated with context. Nothing is swallowed silently.
- Resources are released on every path. Inputs from outside are validated at the boundary, once.
- No copy-pasted block that should be one function, and no shared function forced onto cases that only look alike.

**Lean**
- No unused imports, variables, parameters, exports, or dependencies introduced by the diff.
- No obvious waste: repeated work in a loop, N+1 queries, loading everything to use one item.

## Limits

- Stay inside the diff. Pre-existing mess in untouched code is reported, not fixed, unless asked.
- Do not reformat files the diff did not touch.
- Do not trade clarity for fewer lines.
- This pass is about quality, not bug hunting or security. Use `flow:security-audit` for the latter.
