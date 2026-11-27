---
name: parallel
description: Split a large task into independent units and build them at the same time in separate git worktrees, one branch and one pull request per unit. Use when the user asks to work in parallel, use worktrees, fan out a task, or produce several PRs from one request.
argument-hint: "<the overall task>"
---

# Parallel worktree development

Goal: turn one large request into several small, independently reviewable pull requests, built concurrently without the branches stepping on each other.

## 1. Decide whether to split at all

Split only when the units are truly independent. Two units are independent when neither needs the other's code to compile, pass tests, or be reviewed. If the work is a chain (B needs A), do it sequentially on one branch, or stack the branches and say so.

Before splitting, read enough of the codebase to know where the seams are. A bad split costs more than no split: merge conflicts, duplicated helpers, and PRs that only make sense together.

## 2. Write the plan

Produce a short table and show it to the user before starting:

| Unit | Branch | Files it owns | Done when |
|------|--------|---------------|-----------|

Rules for the plan:

- Each file is owned by at most one unit. If two units must touch the same file, either merge the units or extract the shared change into a "foundation" unit that lands first.
- Shared contracts (types, API shapes, schema) are decided in the plan, written down verbatim, and handed to every unit that depends on them. Units do not invent their own.
- Keep it to 2–5 units. More than that and review becomes the bottleneck.
- Branch names: `<type>/<short-slug>`, e.g. `feat/rate-limiter`, `fix/login-redirect`.

If the user has not asked for parallel agents explicitly and the plan needs more than three, confirm before launching: each agent spends tokens on its own.

## 3. Launch one worker per unit

Launch all workers in a single message so they run concurrently. Use the `flow:worktree-worker` agent with `isolation: "worktree"` so each gets its own checkout. If that agent type is unavailable, use a general-purpose agent with the same isolation.

Each worker starts with no knowledge of this conversation. Its brief must contain:

- The goal of its unit, in one or two sentences, and why it matters.
- The exact files it owns, and an explicit instruction not to edit anything else.
- The shared contracts, verbatim.
- How to run the tests and linter in this repo (the actual commands).
- The branch name to use, and the base branch.
- The definition of done: tests added and passing, docs updated, changes committed on the branch. Workers commit; they do not push or open PRs unless the user asked for that.

When the user wants to drive the sessions by hand instead (separate terminals), create the worktrees with the bundled script and tell them which directory to open for each unit:

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/wt.sh" new feat/rate-limiter main
"${CLAUDE_PLUGIN_ROOT}/scripts/wt.sh" list
```

## 4. Verify every unit yourself

A worker's report is a claim, not evidence. For each returned branch:

1. Read the diff (`git diff <base>...<branch>`). Confirm it stayed inside its owned files.
2. Run the tests in that worktree yourself and read the output.
3. Check that it honoured the shared contracts exactly.

Send a worker back with specific corrections rather than fixing its branch yourself, unless the fix is a line or two.

## 5. Check the units fit together

Before any PR is opened, confirm the branches merge cleanly with each other: create a throwaway integration branch from the base, merge every unit into it, and run the full test suite. Delete the integration branch afterwards. A conflict here means the split was wrong; fix it now, not in review.

## 6. Open the pull requests

Pushing and opening PRs is visible to others. Do it when the user has asked for PRs; otherwise report the branches and stop there. For each unit follow the `flow:pr` skill. In each PR body, name the sibling PRs and state the merge order if one matters.

## 7. Clean up

After the PRs exist, remove worktrees that are no longer needed (`wt.sh rm <branch>`). Never remove a worktree with uncommitted changes without showing the user what is in it first.

## Report

End with a table: unit, branch, PR link (or "not pushed"), test result, and anything the reviewer should know. State failures plainly.
