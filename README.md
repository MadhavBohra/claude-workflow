# claude-workflow

A personal Claude Code plugin that travels with you: install it on any machine and every session gets the same workflow for building in parallel worktrees, shipping tested and documented pull requests, keeping code clean, auditing for security problems, and spending fewer tokens.

It is a plugin marketplace containing one plugin, `flow`.

## Install

In any Claude Code session:

```
/plugin marketplace add MadhavBohra/claude-workflow
/plugin install flow@claude-workflow
```

Or from a shell:

```bash
claude plugin marketplace add MadhavBohra/claude-workflow
claude plugin install flow@claude-workflow
```

Update later with `claude plugin marketplace update claude-workflow`.

To try a local checkout without installing: `claude --plugin-dir ./plugins/flow`.

## What is in it

### Skills

Claude loads a skill on its own when the task matches, or you can call it by name.

| Skill | Use it for |
|-------|-----------|
| `/flow:parallel <task>` | Split a large task into independent units, build each in its own git worktree with its own agent, verify them, and open one PR per unit |
| `/flow:pr` | Take a branch through scope, test, safety, docs, and commit gates, then open a PR with a description a reviewer can act on |
| `/flow:test` | Write tests that can actually fail: right level, edge cases, failure paths, regression test first for bugs |
| `/flow:docs` | Update README, API docs, comments, and changelog to match a change |
| `/flow:clean-code` | Review the diff for naming, duplication, dead code, and over-engineering, and fix it without changing behaviour |
| `/flow:security-audit` | Trace untrusted input to dangerous sinks across a diff or repo; report only verified findings with fixes |
| `/flow:cloudflare-security` | Review Workers, Pages, D1/KV/R2, wrangler config, API tokens, and zone settings |
| `/flow:lean` | Cut token use: targeted reads, quiet commands, delegation, concise replies |

### Agents

| Agent | Role |
|-------|------|
| `flow:worktree-worker` | Implements one unit on its own branch in an isolated worktree, stays inside its assigned files, and reports with evidence |
| `flow:security-auditor` | Read-only reviewer for one area of a codebase; returns verified findings with `file:line` |

### Safety hook

A `PreToolUse` hook checks every shell command Claude is about to run and blocks three things:

- `git commit` when the changes being committed contain something that looks like a credential (AWS, GitHub, Slack, Anthropic, OpenAI, Stripe, Google keys; private key blocks)
- force-pushes to `main` or `master`
- `rm -r` of `/` or your home directory

It needs `python3` and does nothing if `python3` is missing. It fails open: if the hook itself errors, the command runs. Set `FLOW_GUARD=off` to disable it.

This is a seatbelt, not a secret scanner. It matches a short list of well-known token formats and will miss others; keep push protection and a real scanner in CI.

### Worktree helper

`plugins/flow/scripts/wt.sh` manages worktrees for when you want to drive parallel sessions by hand:

```bash
wt.sh new feat/rate-limiter main   # creates ../<repo>-worktrees/feat-rate-limiter and prints the path
wt.sh list
wt.sh rm feat/rate-limiter         # refuses if there are uncommitted changes; keeps the branch
```

Then run `claude` in each directory.

## A typical session

```
/flow:parallel add rate limiting, audit logging, and an admin export endpoint
```

Claude proposes the split and which files each unit owns, launches one worker per unit in separate worktrees, checks each diff and test run itself, confirms the branches merge together, and then (if you asked for PRs) opens one per unit using the `/flow:pr` gates.

## Adding your own skills

Create `plugins/flow/skills/<name>/SKILL.md`:

```markdown
---
name: my-skill
description: What it does and when Claude should use it. This line decides whether the skill is picked up.
---

Instructions for Claude.
```

Bump `version` in `plugins/flow/.claude-plugin/plugin.json`, commit, and push. Other machines pick it up on the next marketplace update.

To include someone else's plugin without copying their code, add an entry to `.claude-plugin/marketplace.json` that points at their repository:

```json
{ "name": "their-plugin", "source": { "source": "github", "repo": "owner/repo" } }
```

Read third-party skills and hooks before installing them. They run with your permissions.

## Development

```bash
python3 -m unittest discover -s tests -v   # hook tests
bash tests/test_wt.sh                      # worktree script tests
claude plugin validate .                   # marketplace manifest
claude plugin validate plugins/flow        # plugin
```

CI runs the tests on every push and pull request.

## License

MIT. See [LICENSE](LICENSE).
