# Authorized Application Security Assessment

Defensive engineering and explicitly authorized assessments only.

## 1. Authorization and scope gate (hard stop)

Before any active probing or exploit validation, confirm:
- Asset owner and explicit authorization basis (own project, written engagement, public bug bounty policy URL + rules).
- Exact in-scope domains, IP ranges, apps, APIs, mobile packages, and environments. Confirm test vs production.
- Explicit exclusions (third-party SaaS dependencies, other customers' accounts, payment providers' production hosts).
- Allowed methods and intensity: passive review, rate-limited requests, fuzzing budget, whether account creation is allowed.
- Test accounts and synthetic data availability; stop conditions and reporting contact.

If authorization or scope is unclear, DO NOT run active scans. Offer source-code review, local Docker lab reproduction, or a written test plan. Public reachability never implies permission.

## 2. Safe validation order (least harmful first)

1. Source code, route definitions, middleware order, and configuration review.
2. Secret and dependency scanning on local files (use `devsecops-guard` or repository-approved scanners).
3. Passive inspection of headers, cookies, TLS config, and exposed client bundles.
4. Authentication/authorization checks with your own test accounts A and B (horizontal/vertical IDOR without touching real users' records — create two synthetic resources and cross-access only those).
5. Minimal non-destructive proof of concept: demonstrate impact with the smallest synthetic marker (e.g. reading a canary string, DNS callback to your own listener), never bulk data download or shell persistence.
6. Document redacted evidence, root cause, and fix; apply fix; retest to close.

## 3. OWASP and business-logic review checklist

- **Access control:** missing middleware on sibling routes, object ID lookup without owner/tenant predicate, mass assignment (binding `role`/`isAdmin` from request body), path normalization bypass (`/api/../admin`), method override headers.
- **Authentication & session:** weak password policy/hashing (bcrypt/argon2 required), token invalidation on logout/password reset, reset token entropy and expiry, MFA bypass via alternate flows, JWT `alg` confusion/`none` acceptance/weak HMAC secret, session fixation, cookie flags (`HttpOnly`, `Secure`, appropriate `SameSite`).
- **Injection:** SQL (parameterized only), command injection (`exec`/`shell=True` with user input), template injection, NoSQL operator injection (`$where`, JSON body keys), header/log CRLF injection, unsafe `unserialize`/`pickle`/`yaml.load` (unsafe loader).
- **XSS / CSRF / SSRF:** reflected/stored/DOM XSS sinks, CSRF on cookie-authenticated state-changing endpoints (SameSite + CSRF token), SSRF on URL fetchers/webhook testers/avatar importers (DNS rebinding, redirect to `169.254.169.254`, IPv6 loopback, decimal/hex IP encodings).
- **File handling:** unrestricted extension/content-type spoofing, polyglot files, path traversal on download/archive extraction (Zip Slip), SVG script execution, storage key collision.
- **Webhooks & callbacks:** missing signature check, comparing non-HMAC or non-constant-time hash, parsing JSON before signature check, replay without event-id deduplication, trusting redirect URL query params as payment proof.
- **Crypto & secrets:** hardcoded keys (run `gate.py`), ECB mode, static IVs, MD5/SHA1 for password hashing, custom encryption, secrets in logs/URLs/analytics/frontend bundles.
- **Supply chain & build:** unpinned CI actions/base images, untrusted PR scripts with secrets in CI (`pull_request_target` danger), postinstall scripts from typosquatted packages, source maps or `.git` exposed in production.

## 4. Risk rating and reporting

Rate by realistic exploitability and impact (privileges needed, user interaction, exposure, data sensitivity, mitigations). Use CVSS only with complete vector assumptions stated; never inflate severity.

Report each finding using `templates/code-review.md` adapted to security: title, severity, affected endpoint/component, preconditions, minimal safe reproduction steps, redacted proof, impact, root cause, server-side fix, regression test, retest result.

## Stop conditions (mandatory immediate halt)

Stop active testing immediately if you encounter: out-of-scope infrastructure or third-party hosts, real customer PII/payment data, unexpected service degradation or errors, WAF/lockout impact on real users, or exploit behavior exceeding authorized scope. Preserve minimal evidence locally, notify the agreed owner, and do not attempt further exploitation on that path.
