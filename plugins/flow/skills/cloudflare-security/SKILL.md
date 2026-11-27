---
name: cloudflare-security
description: Security review for projects on Cloudflare - Workers, Pages, D1, KV, R2, Durable Objects, wrangler configuration, API tokens, and zone settings such as WAF, TLS, and Access. Use when auditing or hardening a Cloudflare deployment, reviewing wrangler.toml or wrangler.jsonc, or before shipping a Worker.
---

# Cloudflare security review

Cloudflare's products change often. Where a setting name or default matters to a finding, confirm it against the current Cloudflare documentation rather than relying on memory, and say when you could not.

Start by finding what is deployed: `wrangler.toml` / `wrangler.jsonc`, `functions/` (Pages), `_headers`, `_routes.json`, Terraform with the `cloudflare` provider, and CI workflows that call `wrangler`.

## Secrets and configuration

- Secrets live in `wrangler secret` or the Secrets Store, never in `[vars]`, source, or committed `.dev.vars` / `.env` files. Check git history too.
- `.dev.vars` and `.wrangler/` are in `.gitignore`.
- Each environment (`[env.production]`, `[env.staging]`) has its own bindings; staging does not point at production data.
- `compatibility_date` is recent, and compatibility flags are understood rather than copied.
- `workers_dev` and preview URLs are disabled or protected for production Workers; they bypass zone-level WAF and Access rules.

## Worker code

- **Auth on every route.** The Worker is the origin; nothing upstream authenticates for it unless Access is configured and the Worker validates the Access JWT (`Cf-Access-Jwt-Assertion`) against the team's certs and audience.
- **Do not trust client-settable headers** for identity or IP. Use `CF-Connecting-IP` and `request.cf`, and remember they are trustworthy only for traffic that actually came through Cloudflare.
- **D1**: always `prepare(...).bind(...)`. Flag any SQL built by string concatenation or template literals.
- **KV / R2 / Durable Object keys** built from user input: check for cross-tenant access (one user reading another's key) and path-like tricks in R2 object names.
- **Outbound `fetch`** to user-supplied URLs is SSRF; allowlist hosts. Watch for service bindings and internal hostnames reachable from the Worker.
- **Webhooks** verify signatures with a constant-time comparison (`crypto.subtle.timingSafeEqual` or `crypto.subtle.verify`), over the raw body.
- **CORS**: no reflected `Origin` with `Access-Control-Allow-Credentials: true`; explicit allowlist.
- **Cache**: responses that vary by user are not cached, or the cache key includes the user. Check for cache deception (`/account/x.css` serving private data) and for `caches.default.put` of authenticated responses.
- **Errors** do not return stack traces or binding names. Logs (`console.log`, Logpush, Tail Workers) do not contain tokens or personal data.
- **Global state**: module-scope variables persist across requests within an isolate. No per-user data there.
- **Rate limiting** on login, signup, password reset, and expensive endpoints, using the Rate Limiting binding or zone rules.
- **Turnstile** tokens are verified server-side via siteverify, once, with the expected hostname/action.

## Storage

- R2 buckets are private unless public access is intended; `r2.dev` public URLs are off in production. Presigned URLs have short expiry and are scoped to a single object and method.
- Uploads: size limits, content-type validation, and user content served from a separate domain or with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`.
- Durable Objects: the ID derivation cannot be steered by one tenant to reach another's object.

## Pages and static assets

- `_headers` sets `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options`, `Referrer-Policy`, and frame restrictions (`frame-ancestors`).
- Preview deployments are behind Access if they expose unreleased or internal features.
- Build-time environment variables are not embedded in client bundles unless meant to be public.

## Account and zone

These live in the dashboard or Terraform; ask the user for access or an export if they are not in the repo.

- **API tokens**: scoped tokens, not the Global API Key. CI tokens limited to the specific account, zone, and permissions; rotated; stored as CI secrets.
- **Members**: 2FA enforced; least privilege roles; audit log reviewed.
- **TLS**: mode Full (strict); minimum TLS 1.2; Always Use HTTPS; HSTS once confident.
- **Origin protection** (if there is an origin behind Cloudflare): origin only accepts Cloudflare traffic via Tunnel, Authenticated Origin Pulls, or an IP allowlist; no DNS record (grey-cloud, old subdomain, MX) leaks the origin IP.
- **WAF**: managed rulesets on; custom rules for admin paths; bot protection as appropriate.
- **DNS**: DNSSEC on; no dangling CNAMEs to deprovisioned services (subdomain takeover); SPF/DKIM/DMARC for mail domains.
- **Access (Zero Trust)**: internal tools behind Access policies with identity, not just IP; session durations set; service tokens rotated.

## CI/CD

- `wrangler deploy` runs only from protected branches; PRs from forks cannot reach deploy secrets.
- The wrangler action and other third-party actions are pinned to a commit SHA.

## Report

Use the format from `flow:security-audit`: severity, location, trace, fix. Separate what was verified in the repo from what needs checking in the dashboard, and list the dashboard items as a checklist the user can walk through.
