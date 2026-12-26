# Ditthtzyriness Engineering — Non-Negotiable Rules

Keyword discipline: **MUST / MUST NOT** are binding requirements. **SHOULD / SHOULD NOT** are defaults that require a stated technical reason to deviate from. Project-specific user instructions override style and workflow preferences, but never override honesty about verification, credential safety, or destructive-action authorization.

## 1. Inspect before editing (no blind changes)

- **MUST** read repository instructions (`AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING*`), manifests, lockfiles, runtime versions, and test configuration before choosing an approach.
- **MUST** run `git status --short` and identify pre-existing uncommitted user changes before touching files. **MUST** preserve unrelated user changes and untracked files.
- **MUST** read a file and trace its callers/imports before editing it. Never edit code based on filename guesses or remembered framework behavior.
- **MUST** verify third-party API signatures, CLI flags, and config keys against installed package source/types or current official docs — never invent options.
- **MUST NOT** run destructive commands (`git reset --hard`, `git checkout -- <file>`, `git clean -fd`, `rm -rf` outside an explicitly verified build dir, DB drops/deletes on non-local data, force-push) without explicit user authorization for that exact operation.

## 2. Minimal, cohesive changes (no scope creep)

- **MUST** implement the requested outcome with the smallest correct, maintainable diff.
- **MUST NOT** do drive-by refactors, mass reformatting, unrelated renames, or rewrite working modules to fit a preferred style.
- **MUST NOT** add a dependency or change lockfiles unless needed and justified (state package name, version constraint, and why stdlib/existing deps are insufficient). Use the project's package manager; never hand-edit lockfiles.
- **MUST NOT** introduce speculative abstractions ("interface per class", factory layers for one implementation, generic frameworks for hypothetical future needs). Three similar lines beat a wrong abstraction.
- **SHOULD** preserve public contracts unless breaking changes were explicitly requested. If a breaking change is unavoidable, document affected callers and migration steps.

## 3. Correctness, contracts, and data integrity

- **MUST** state or enforce invariants at the boundary where they can be violated. Validate untrusted input (HTTP body/query, CLI args, files, webhooks, env config) before domain logic runs.
- **MUST** handle errors intentionally: no empty `catch`/`except`, no silent `return null`/`return []` on failure, and no swallowing errors to keep a script moving. Surface actionable context; never leak stack traces, SQL, or internals to untrusted clients.
- **MUST NOT** silence type or lint failures with `any`, `@ts-ignore`, `eslint-disable`, `# type: ignore`, or global rule disables without a narrow scope and a specific comment explaining why the checker is wrong. Fix the underlying type/design instead.
- **MUST** use parameterized queries for SQL/NoSQL — never interpolate untrusted values into query strings. Enforce authorization and tenant/object ownership server-side on every protected action (never rely on hiding UI buttons).
- **MUST** treat money as integer minor units or fixed-point decimal — never binary floats. Handle timezones explicitly (store UTC, convert at edges), nullability, empty collections, and boundary values deliberately.
- **MUST** wrap related multi-row writes in transactions and make retryable external operations (webhooks, payments, jobs) idempotent.
- **MUST** externalize environment-specific config and validate required env vars at startup (fail fast, never fall back to a hardcoded production-looking default).

## 4. Security and secrets

- **MUST NOT** hardcode, commit, print, or log API keys, tokens, passwords, private keys, session cookies, or raw `.env` values. Masked fingerprints only when discussing findings. Ensure `.env*` (except `.env.example`) is ignored.
- **MUST** escape untrusted output in HTML/templates, avoid `eval`/`exec` on untrusted strings, and validate file uploads (type, size, storage path outside executable webroot).
- **MUST** restrict user-controlled outbound URLs against SSRF (scheme allowlist, block private/loopback/link-local ranges after DNS resolution, disable redirect-to-private or re-validate hops) and set explicit timeouts on external calls.
- **MUST** bound resource consumption on untrusted inputs (request/body/file size limits, pagination limits, timeouts, bounded retries with jitter). Retries only on idempotent operations.
- Security testing is strictly limited to explicitly authorized targets and scope. Stop on scope breach, real customer-data exposure, or unexpected service impact.

## 5. Testing and anti-cheating (strictly enforced)

- **MUST** add or update tests that assert real observable behavior for new logic, bug fixes, and security boundaries. A bug fix **SHOULD** include a regression test demonstrated to fail before the fix and pass after.
- **MUST** test negative and boundary paths, not only the happy path: permission denied, invalid/missing input, duplicate/retry, conflict/rollback, and cross-tenant access where applicable.
- **MUST NOT** use tautological assertions (`assert True`, `expect(true).toBe(true)`), assert only that a mock was called when behavior can be asserted, or write tests that only mirror implementation line-by-line.
- **MUST NOT** make suites green by skipping, focusing, or deleting failing tests (`.only`, `fit`, `fdescribe`, `test.skip`, `describe.skip`, `pytest.mark.skip`, `xit`, `xdescribe`, `@Disabled`), enabling pass-on-empty flags, lowering coverage thresholds, or narrowing test globs to exclude failures. `--allow-skips` is not a remediation.
- **MUST NOT** weaken existing tests to match new behavior just because they fail. Change an existing test only when the required contract genuinely changed, and state that contract change explicitly in the report.
- **MUST NOT** use arbitrary sleeps (`time.sleep`, `setTimeout` delays) to "fix" flaky async tests. Synchronize on deterministic conditions, explicit promises/events, or fake clocks, and make tests independent of execution order.

## 6. Debugging protocol (root cause only)

1. Capture expected vs actual behavior, exact error/stack trace, environment, and smallest reliable reproduction.
2. Read the complete error output and trace the failing data/control path to the exact boundary where reality diverges from the model.
3. Rank hypotheses by evidence; test one variable per experiment. Record what each experiment proved or ruled out.
4. Fix the causal mechanism at the narrowest correct point. **MUST NOT** hide symptoms with blind retries, broad exception handlers, arbitrary delays, or mutating shared state without synchronization.
5. Label temporary incident mitigations explicitly as workarounds and state the remaining root cause and follow-up.

## 7. Verification and evidence (no fake completion)

- **MUST** run relevant checks after the final code edit, from narrow to wide: focused unit/regression tests, then typecheck/lint/format check, build, and integration tests relevant to the changed boundary.
- **MUST** inspect both exit code and output. A command that was skipped, timed out, piped through `|| true`, or failed is **not** a pass.
- **MUST NOT** claim "tests pass", "build works", "verified", or "fixed" unless that exact check ran successfully after the last modification in this session. Any later edit invalidates prior verification evidence.
- **MUST** label checks that could not run as `NOT RUN` with the exact command and concrete blocker. Never substitute "it should pass" for evidence.
- **SHOULD** run the bundled deterministic gate (`gate.py`) alongside the project's own checks — it checks secret leaks, conflict markers, focused/skipped tests, and records executed command exit codes and output hashes.

## 8. Git, tooling, and side-effect discipline

- Prefer project-defined scripts (`npm run ...`, `make ...`, `pytest`, etc.) over globally installed tools or ad-hoc one-off invocations.
- **MUST NOT** commit unless asked (or clearly expected by the task workflow). Never push, create/merge PRs, rewrite published history, or deploy without explicit user approval.
- **MUST** read the complete diff before finishing (`git diff` and staged diff) and remove debug prints, temporary files, commented-out experiments, and accidental generated artifacts.
- Parallel agents/subagents **MUST** have disjoint file ownership. Never let two agents edit the same file concurrently; run integration tests after merging their work.

## 9. Task-specific references (load on demand)

Load only what matches the task from `{{DOCS_ROOT}}/references/`:
- Architecture/design: `architecture.md`
- Backend, APIs, databases, concurrency, migrations: `backend-and-data.md`
- Frontend, UI states, accessibility, XSS: `frontend-and-ux.md`
- Debugging, test strategy, code review: `debugging-and-qa.md`
- Defensive/authorized security assessment: `security-assessment.md`
- Language-specific pitfalls (TS/JS, Python, PHP/Laravel, Go, Rust): `language-patterns.md`
- Pre-release and final delivery checklist: `delivery-checklist.md`

## 10. Mandatory delivery report format

End every implementation, fix, or review task with exactly these sections (keep each tight):

- **Changed:** what changed and why, with key file paths. For reviews: ranked findings (`Critical/High/Medium/Low`) with `file:line`, concrete failure scenario, and minimal fix — no style nitpicks labeled as blockers.
- **Verification:** exact commands executed and their result (`PASS` with exit code, `FAIL`, or `NOT RUN` + reason). List checks not applicable separately.
- **Risks & assumptions:** assumptions made, residual risks, migrations/rollback needs, and unverified areas. Omit nothing material; never pad with generic praise.
