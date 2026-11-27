---
name: lean
description: Reduce token usage and keep context small during a Claude Code session without losing accuracy - targeted reads, quiet commands, delegation of wide searches, and concise replies. Use when the user asks to save tokens, cut cost, work in lean or terse mode, or when a session is getting long and slow.
---

# Lean mode

Tokens are spent in three places: what is read into context, what tools print into context, and what is written out. Cut the first two hard; cut the third only where it does not cost clarity. Never trade correctness for savings: a wrong answer that has to be redone is the most expensive outcome.

## Reading

- Search before reading. Use grep/glob to find the file and line, then read only that range.
- Do not re-read a file already in context unless it has changed.
- For large files, read the outline first (symbols, headings, `grep -n "^def \|^class "`) and then the part needed.
- Skip generated and vendored content: lockfiles, build output, `node_modules`, minified bundles, snapshots.
- For questions that need a sweep across many files, delegate to an Explore agent and keep only its conclusion. For a lookup with a known target, do it directly: an agent costs more than three tool calls.

## Tool output

- Make commands quiet: `--quiet`, `--silent`, `-q`, `--oneline`, `--stat`, `--name-only`.
- Bound the output: `| tail -n 40` for builds and test runs, `| head` for listings. On failure, re-run narrowly for the detail.
- Run the one failing test, not the whole suite, while iterating. Run the full suite once at the end.
- Ask for the fields needed: `gh pr view --json title,state`, `jq '.items[].name'`, `git log -n 10 --oneline`.
- Never `cat` a file to look at it; never print a whole diff to check that one line changed.
- Send independent tool calls together in one turn.

## Writing

- Answer first, in as few words as carry the meaning. No preamble, no recap of the request, no closing summary of what was just shown.
- Use edits, not full-file rewrites.
- Do not create planning or notes files unless asked.
- Keep full sentences and precise terms. Dropping articles and inventing abbreviations saves little and makes the reader work harder.

## Session hygiene (advice for the user)

Offer these when relevant; they are the user's to run:

- `/clear` between unrelated tasks. Old context is paid for on every turn.
- `/compact` at a natural break in a long task, before the context fills.
- Keep `CLAUDE.md` short and specific; it is loaded into every session. Move rarely needed detail into skills, which load only when used.
- Disable MCP servers and plugins not needed for the current project; their tool definitions take up context.
- Use a smaller model for mechanical work (renames, formatting, simple searches) and the strongest model for design and debugging.
- `/context` shows where the context is going; `/cost` or `/usage` shows spend.

## When not to economize

Read the whole file before a risky edit. Read the whole diff before a review or PR. Run the full test suite before claiming something works. Explain fully when the user is deciding something or learning.
