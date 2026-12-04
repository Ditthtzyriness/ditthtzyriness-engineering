# Debugging, QA, and Code Review

## Investigation record

Capture:
- Expected result.
- Actual result.
- Environment and version.
- Reproduction steps.
- Frequency and blast radius.
- Relevant logs, traces, and recent changes.
- Workarounds already attempted.

Redact credentials, personal data, and customer payloads before sharing evidence.

## Root-cause method

1. Reproduce reliably.
2. Reduce to the smallest failing input or sequence.
3. Identify the boundary where expected and actual behavior diverge.
4. Form explicit hypotheses and rank them by evidence.
5. Change one variable per experiment.
6. Confirm the causal mechanism.
7. Add a regression test.
8. Fix the cause and verify adjacent behavior.

A workaround may be appropriate for incident mitigation, but label it as a workaround and track the underlying fix.

## Test strategy

Use a risk-based test pyramid:
- Unit tests for deterministic domain rules and edge cases.
- Integration tests for persistence, queues, external adapters, and framework wiring.
- Contract tests for API and service boundaries.
- End-to-end tests for a small number of critical user journeys.
- Performance and resilience tests for evidenced bottlenecks and critical failure modes.

Test:
- Valid, invalid, missing, boundary, and adversarial inputs.
- Permission-denied and cross-tenant access.
- Duplicate requests and retry behavior.
- Partial failures and transaction rollback.
- Time zones, locale, encoding, and numeric boundaries where relevant.
- Concurrency and ordering where state can race.
- Loading, empty, error, and recovery states in user interfaces.

## Test quality

A useful test has a clear behavior name, meaningful assertions, deterministic setup, and independent execution. Avoid brittle snapshots, arbitrary sleeps, excessive mocking, and tests coupled to private implementation details.

## Review finding format

**[Severity] Short title**
- Location: file and relevant function/line.
- Evidence: what the code does.
- Impact: realistic consequence.
- Conditions: what must be true for it to occur.
- Recommendation: actionable fix.
- Test: how to prevent regression.

Severity guidance:
- Critical: likely compromise, catastrophic data loss, or broad system failure.
- High: serious security, integrity, or availability impact.
- Medium: meaningful defect with bounded impact or specific preconditions.
- Low: limited impact, maintainability issue with concrete future cost.
- Informational: observation or improvement, not a defect.

Do not inflate severity. Distinguish confirmed defects from potential risks.
