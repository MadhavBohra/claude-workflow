---
name: pr
description: Take the current branch from "code written" to a reviewable pull request - self-review, tests, docs, clean commits, and a PR description a reviewer can act on. Use when the user asks to open, prepare, or write up a pull request.
argument-hint: "[base branch]"
---

# Prepare and open a pull request

A good PR is small, does one thing, proves it works, and tells the reviewer where to look. Work through the gates in order; do not open the PR until all pass, or until the user accepts a stated exception.

## Gate 1: Scope

- Run `git status` and `git diff <base>...HEAD`. Read the whole diff.
- If on the default branch, create a branch first.
- Remove anything unrelated to the PR's purpose: stray formatting, debug prints, commented-out code, unrelated refactors. Unrelated but worthwhile changes go in their own PR.
- If the diff is over roughly 400 changed lines of hand-written code, propose a split.

## Gate 2: Correctness

- Run the project's tests, linter, type checker, and build. Find the real commands in `package.json`, `Makefile`, `pyproject.toml`, CI config, or `CLAUDE.md`; do not guess.
- New behaviour has tests; a bug fix has a test that failed before the fix. Use the `flow:test` skill if coverage is missing.
- Read the output. "It ran" is not "it passed".

## Gate 3: Safety

- Scan the diff for secrets, tokens, private URLs, and personal data.
- For changes touching auth, input handling, file paths, shell commands, SQL, deserialization, or dependencies, run the `flow:security-audit` skill scoped to the diff.

## Gate 4: Docs

- Public behaviour changed → the README, API docs, or changelog change in the same PR. Use the `flow:docs` skill.
- New config, environment variables, or migrations are documented where an operator will find them.

## Gate 5: Commits

- Each commit builds and has a message that says why, not just what. Follow the repo's existing convention (check `git log`); default to Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`).
- Do not rewrite history that has already been pushed and shared unless the user asks.

## Open the PR

Push and create the PR with `gh pr create`. If the repo has a PR template, fill that in instead of the structure below.

```markdown
## What
One or two sentences: the change, from the user's or caller's point of view.

## Why
The problem this solves. Link the issue.

## How
The approach, and the one or two decisions a reviewer might question, with the reason for each.

## Testing
What was run and the result. Exact commands. Manual steps if any.

## Risk
What could break, how it would be noticed, how to roll back. "Low: additive, behind flag X" is a fine answer.

## Reviewer notes
Where to start reading. Anything deliberately left out and tracked elsewhere.
```

Rules for the description:

- Write for someone who has not seen this conversation. No references to "as discussed".
- State what was verified and what was not. Never claim tests pass that were not run.
- Title under 70 characters, imperative mood, matching the commit convention.
- Open as draft if any gate was skipped, and say which one in the body.

After opening, give the user the PR URL and a one-line status of CI if it has started.
