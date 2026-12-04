# Delivery and Release Checklist

## Before implementation
- [ ] Requirements and acceptance criteria are clear.
- [ ] Repository instructions and conventions have been inspected.
- [ ] Existing user changes are understood and preserved.
- [ ] Risks, dependencies, and compatibility constraints are identified.

## Before completion
- [ ] Focused tests and regression tests were run.
- [ ] Type checks, lint, formatting, and build were run where available.
- [ ] Relevant integration/security checks were considered.
- [ ] Full diff was reviewed.
- [ ] No secrets, debug code, accidental files, or unrelated changes remain.
- [ ] Migrations and deployment order are documented.
- [ ] Rollback or recovery considerations are understood.
- [ ] Known limitations and unrun checks are explicit.

## Release considerations
- [ ] Configuration and secrets are supplied through approved mechanisms.
- [ ] Observability covers critical paths.
- [ ] Timeouts, retries, and resource limits are appropriate.
- [ ] Data migration is safe for production data volume.
- [ ] Feature flags or staged rollout are used when risk warrants them.
- [ ] Ownership and operational response are clear.

## Final report

Summarize:
1. What changed.
2. Why the approach was chosen.
3. Exact checks run and their outcomes.
4. Checks not run and why.
5. Risks, assumptions, and recommended next steps.
