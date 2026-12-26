# Delivery and Release Checklist

## Before first edit (mandatory)
- [ ] Repository instructions and contribution docs read.
- [ ] `git status --short` checked; pre-existing user changes and untracked files identified and protected.
- [ ] Relevant callers, tests, and manifest/lockfile scripts inspected.
- [ ] Concrete acceptance criteria and non-goals stated; ambiguous irreversible choices clarified with user.
- [ ] No production/third-party target touched without explicit authorization.

## Before reporting completion (mandatory)
- [ ] Change is minimal and scoped; unrelated files and formatting untouched.
- [ ] New logic and bug fixes covered by behavior-asserting tests (regression test demonstrated failing before fix where feasible).
- [ ] No skipped/focused tests, tautological assertions, or coverage/tsconfig/lint weakening introduced to pass the suite.
- [ ] Type/lint suppressions absent or narrowly justified inline with a concrete reason.
- [ ] Secrets only from env/secret manager; `.env.example` updated with placeholders if new env vars were added (without real values).
- [ ] Full `git diff` (and `git diff --cached` if applicable) reviewed line by line for debug code, secrets, accidental artifacts, and unrelated edits.
- [ ] All verification commands run **after the final edit** with exit codes checked. Any post-check edit triggers re-running affected checks.

## Verification evidence report
Record exact command strings and exit codes (`0` only for PASS). Example:

```text
python3 -m pytest tests/test_payments.py -q   -> PASS (exit 0, 24 passed)
npm run typecheck                             -> PASS (exit 0)
npm run lint                                  -> FAIL (exit 1, pre-existing warnings in unrelated.ts -> listed in Risks)
npm run build                                 -> NOT RUN (Docker daemon unavailable in sandbox)
```

Optionally run `gate.py --run "<cmd>"` to emit `.engineering-gate/report.json` with timestamps and output SHA-256 hashes. Never invent or round up a failing command to a pass.

## Release and operational readiness (for deployable changes)
- [ ] Config/secrets supplied by approved secret mechanism; new config has safe defaults or fail-fast startup validation.
- [ ] DB migrations use expand-migrate-contract where needed; backfills batched/resumable; lock impact assessed on realistic table sizes; rollback/repair plan documented.
- [ ] Backward compatibility during rolling deploy considered (old app version running against new schema and new app reading old rows in flight).
- [ ] Observability in place: structured logs with correlation IDs, metrics on error rate/latency, alerts tied to actionable symptoms. No PII/secrets in logs.
- [ ] Timeouts, bounded retries with jitter, rate limits, and resource limits configured on external calls.
- [ ] Rollout strategy stated when risk warrants it: feature flag, canary percentage, staged rollout, kill-switch behavior. Flag owner and cleanup date defined.
- [ ] Dependency changes reviewed (`npm audit`/`pip-audit`/`composer audit` where available); lockfile updated via package manager only.

## Final response contract
Use the three mandatory headings: **Changed**, **Verification**, **Risks & assumptions**. Concise, factual, zero hype.
