# Debugging, QA, and Code Review

## Investigation record

Capture before changing code:
- Expected behavior and actual observed behavior (exact outputs, not adjectives like "broken").
- Environment: runtime/framework version, OS, dependency lock hash, feature flags, DB engine/version.
- Minimal deterministic reproduction steps and inputs.
- Frequency, first known occurrence, recent deploys/commits, and blast radius.
- Relevant stack traces and redacted logs (never paste tokens, cookies, `.env`, or personal data).

## Root-cause protocol

1. Reproduce locally or in a controlled test harness. If reproduction is intermittent, capture boundary timestamps/correlation IDs rather than retrying blindly.
2. Reduce to the smallest failing input or sequence (bisect inputs/data/state).
3. Locate the exact boundary where expected and actual state diverge (controller -> service -> repository -> DB / external API).
4. Write down 2–4 ranked hypotheses with evidence for/against each. Design the cheapest experiment that distinguishes them.
5. Change one variable per experiment. Record result.
6. Confirm the mechanism explains all observed symptoms (including why it only fails sometimes).
7. Add a regression test that fails on the buggy code and passes with the fix. If the harness cannot run, state the blocker explicitly and still write the test when test infrastructure exists.
8. Fix the cause with the narrowest diff; run focused and adjacent tests.

Mitigation vs fix: rolling back a deploy, disabling a feature flag, or rate-limiting traffic is valid incident mitigation. Report it as a mitigation with the root cause still open — never as "fixed".

## Test strategy by boundary

- **Unit tests:** deterministic domain rules, pricing/discount logic, state machines, parsing/validation, permission policy functions. High signal, no network/DB.
- **Integration tests:** real DB engine or faithful container (not SQLite pretending to be Postgres/MySQL when SQL dialect, constraints, or locking behavior matters), migrations from scratch and upgrade path, repository queries, cache serialization, queue workers, external HTTP adapters with recorded/mocked transport at the HTTP boundary (not mocking internal private functions).
- **Contract tests:** OpenAPI/schema compatibility, response status codes and error envelopes, webhook signature verification and payload schemas.
- **End-to-end tests:** 3–10 critical user journeys (signup/login, checkout/payment callback, RBAC admin action), run headless, isolated test data per worker.
- **Performance/resilience tests:** only where a budget or failure mode is stated; assert p95/p99 or resource bounds with realistic data volumes.

## Mandatory edge-case matrix

For every non-trivial feature, cover what applies from:
- **Input:** empty string, whitespace-only, Unicode/emoji, very long string, negative/zero/max integer, decimal rounding, missing optional fields, unknown extra fields, duplicate keys.
- **AuthN/AuthZ:** unauthenticated, expired session/token, insufficient role, horizontal IDOR (user A requesting user B's object ID), cross-tenant access.
- **Concurrency & retries:** duplicate submit (double-click), concurrent updates to the same row (optimistic/pessimistic locking or version check), webhook delivered twice or out of order, partial failure after external side effect succeeded.
- **Time & locale:** DST transitions, month-end/leap-day, timezone offsets, monotonic vs wall-clock deadlines, clock skew.
- **Failure:** timeout, connection reset, non-JSON response from upstream, disk/queue full, DB deadlock retry.

## Test quality bar

- Test names describe behavior and condition (`rejects_expired_coupon_code`, `rolls_back_balance_when_ledger_write_fails`).
- Assert outcomes/observable state, not implementation internals or private method call counts.
- Use minimal mocks at external boundaries. Excessive mocking of the system under test produces tests that pass while production breaks.
- Deterministic: no reliance on wall-clock `now()` (inject clock or freeze time), random IDs without seed where assertions depend on them, test order, shared mutable DB rows, or arbitrary `sleep`.
- Independent cleanup or transaction rollback per test; unique tenant/user IDs per parallel worker.
- Snapshots allowed only for stable structured serializations, small and human-reviewed; never giant HTML blobs nobody reads.

## Code review output standard

Every finding MUST use this format:

```text
[Severity] Short, concrete title
Location: path/to/file.ext:LINE (function/handler)
Evidence: what the code actually does (quote 1-3 relevant lines or explain the path)
Failure scenario: specific input/state/preconditions -> concrete bad outcome
Impact: data loss / auth bypass / wrong money math / outage / bounded UX bug
Fix: minimal concrete change (code sketch allowed)
Test: regression test that would catch this
```

Severity calibration:
- **Critical:** confirmed remote compromise/auth bypass, cross-tenant data exposure, catastrophic irreversible data loss, severe secret leak.
- **High:** serious integrity/availability defect, payment/credit double-spend, privilege escalation requiring specific role, crash on common valid input.
- **Medium:** real functional bug with bounded preconditions, N+1 causing measured degradation, missing rate limit on non-critical path, broken edge case.
- **Low:** concrete maintainability hazard with foreseeable cost, missing helpful error context. Do not label formatting, naming taste, or personal style preferences as defects.

Finish with verdict: `Ready`, `Needs changes`, or `Needs evidence` (with exact commands/checks that would resolve uncertainty). If no defects are found, state `No blocking findings` and list residual areas not verified — never invent findings to look thorough.
