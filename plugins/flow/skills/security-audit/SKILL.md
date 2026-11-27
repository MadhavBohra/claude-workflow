---
name: security-audit
description: Audit a diff, directory, or whole repository for security vulnerabilities - injection, broken auth and access control, secrets, unsafe deserialization, SSRF, path traversal, dependency and supply-chain risk - and report verified findings with fixes. Use when asked for a security review or audit, or before merging changes that touch auth, input handling, crypto, or dependencies.
argument-hint: "[diff | path | repo]"
---

# Security audit

This is defensive review of code the user owns or is authorized to assess. Report only findings you have traced through the code; an unverified guess presented as a vulnerability wastes the reader's time and erodes trust in the real ones.

## 1. Scope and map

- Default scope is the current diff against the base branch. Use the whole repo only when asked.
- Identify the stack, the entry points (HTTP routes, CLI args, queue consumers, webhooks, file uploads, scheduled jobs), the trust boundaries, and what is worth protecting (credentials, personal data, money, admin actions).
- For a whole-repo audit over a large codebase, delegate one area per `flow:security-auditor` agent and merge the results; give each the entry points and the checklist below.

## 2. Trace untrusted input

For each entry point, follow attacker-controlled data to where it is used. A finding needs a source, a sink, and no effective check in between.

| Class | Look for |
|-------|----------|
| Injection | String-built SQL/NoSQL, shell commands, `eval`, template rendering of user data, LDAP/XPath, header injection |
| XSS | Unescaped output, `innerHTML`, `dangerouslySetInnerHTML`, user-controlled URLs in `href`/`src`, missing CSP |
| Access control | Endpoints without an auth check; object IDs taken from the request without an ownership check (IDOR); role checks only in the client |
| Authentication | Weak password hashing, predictable tokens, missing expiry, JWT `alg` confusion or unverified signatures, session fixation |
| SSRF | Server-side fetch of a user-supplied URL without an allowlist; redirects followed into internal ranges |
| Path traversal | User input joined into filesystem paths; archive extraction without path checks |
| Deserialization | `pickle`, `yaml.load`, Java/PHP native deserialization, or similar on untrusted data |
| Crypto | Home-made crypto, ECB, static IVs, MD5/SHA1 for security, non-constant-time comparison of secrets, `Math.random` for tokens |
| Secrets | Keys, tokens, passwords in code, config, logs, error messages, or git history |
| CSRF / CORS | State-changing requests without CSRF defence; `Access-Control-Allow-Origin` reflecting the origin with credentials |
| Data exposure | Verbose errors, over-broad API responses, sensitive data in logs or URLs |
| Resource abuse | Unbounded input size, regex backtracking, missing rate limits on auth and expensive endpoints |
| Race conditions | Check-then-act on balances, quotas, single-use tokens |

## 3. Dependencies and configuration

- Run the ecosystem's audit tool when available (`npm audit`, `pip-audit`, `cargo audit`, `govulncheck`, `bundle audit`) and report results that are reachable from this code.
- New dependencies in the diff: is the package what it claims to be (name typos, recent ownership change, install scripts)? Is the version pinned and the lockfile committed?
- CI/CD: workflows that run untrusted PR code with secrets, unpinned third-party actions, over-broad tokens.
- Infrastructure config: public buckets, `0.0.0.0` bindings, debug mode, default credentials, containers running as root. For Cloudflare projects also run `flow:cloudflare-security`.

## 4. Verify each candidate

Before reporting, try to disprove it:

- Is the input really attacker-controlled at that point?
- Is there validation, an ORM, a framework default, or middleware that already neutralizes it?
- Is the code reachable in production?

Drop what does not survive. Mark what you could not fully confirm as "needs confirmation" and say what would confirm it. Do not run exploits against live systems.

## 5. Report

Order by severity. For each finding:

- **Title and severity** (Critical / High / Medium / Low), with the reasoning: what an attacker gains and what they need.
- **Location**: `file:line`.
- **Trace**: source → sink, in a sentence or two.
- **Fix**: the specific change, preferably as a patch. Prefer the framework's safe API over hand-rolled sanitizing.

Finish with what was in scope, what was not examined, and which tools were run. If nothing was found, say so and state the coverage; do not pad the report with generic advice.

Apply fixes only when asked. When fixing, add a test that fails on the vulnerable code.
