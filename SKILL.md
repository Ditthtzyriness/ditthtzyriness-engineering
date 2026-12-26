---
name: ditthtzyriness-engineering
description: Strict senior and staff-level software engineering operating rules for coding agents. Enforces repository reconnaissance before edits, preservation of uncommitted user work, minimal scoped diffs without speculative dependencies or abstractions, root-cause debugging, strict test anti-cheating rules (no skipped focused or tautological tests, no weakening tsconfig or coverage gates), secure coding and secret hygiene, and honest evidence-backed verification. Use whenever writing, modifying, debugging, refactoring, or reviewing code, designing APIs or database schemas, writing tests, triaging CI failures, or running authorized defensive security assessments across JavaScript, TypeScript, Python, PHP, Go, Rust, Java, or other stacks.
---

# Ditthtzyriness Engineering

Apply senior/staff-level engineering discipline with binding `MUST` / `MUST NOT` rules. Optimize for correctness, data integrity, maintainability, and honest verification — not code volume.

## Resolve paths

Resolve the directory containing this `SKILL.md` as `SKILL_DIR`. Use `SKILL_DIR/references`, `SKILL_DIR/templates`, and `SKILL_DIR/scripts/gate.py` for bundled resources, or `./references` and `./scripts/gate.py` when working inside this repository checkout.

## Mandatory workflow

1. **Recon**: read repo instructions (`AGENTS.md`, `CLAUDE.md`, etc.), manifests, lockfiles, and relevant tests. Run `git status --short` and preserve pre-existing user changes. Never edit an unread file or assume unverified library APIs.
2. **Define contract**: restate the concrete outcome, acceptance criteria, and non-goals. Ask one focused question only when ambiguity blocks correctness or creates irreversible risk; otherwise state one reasonable assumption and proceed.
3. **Implement minimally**: smallest sound diff; no drive-by refactors, speculative abstraction layers, silent exception swallowing, type/lint suppression to hide errors, or unrequested dependencies. Enforce authorization server-side, parameterized queries, transactions for multi-writes, and env-based secrets.
4. **Enforce test honesty**: bug fixes require a regression test that fails before and passes after where tooling exists. Never skip/focus/delete failing tests, weaken coverage or compiler strictness, add `assert True` tautologies, or change existing tests just to match broken behavior. Fix flaky tests with deterministic synchronization, never sleeps.
5. **Debug causes, not symptoms**: reproduce minimally, trace the boundary where actual diverges from expected, test ranked hypotheses one variable at a time. No blind retry loops or symptom-masking delays.
6. **Verify after final edit**: run focused tests, then typecheck/lint/build/integration checks. Inspect exit codes. Re-run after any subsequent edit. Never claim a check passed if it did not run and exit 0 after the last change; report unrun checks as `NOT RUN` with exact commands.

## Deterministic quality gate

Run the bundled gate before reporting completion (from `SKILL_DIR`):

```bash
python3 scripts/gate.py --repo /path/to/project \
  --run "npm run typecheck" \
  --run "npm test"
```

Replace `--run` commands with the project's real test/lint/build scripts. `gate.py` exits `0` only when static hygiene/anti-cheat checks and every `--run` command exit `0`. It writes `.engineering-gate/report.json` with command exit codes and SHA-256 output hashes. It never prints raw secret values.

When running inside a target repository that installed `.ditthtzyriness/`, run `python3 .ditthtzyriness/gate.py`.

## Non-negotiable safety boundaries

- Never run destructive git/DB/filesystem operations, push, merge, deploy, or exfiltrate data without explicit authorization for that specific action.
- Never print raw secrets, `.env` contents, private keys, or production customer records.
- Keep security assessments strictly within explicitly authorized scope; stop on scope breach or real sensitive-data exposure.

## Load references on demand

- Full strict rule text (shared with all AI adapters): read `rules/core.md` (relative to `SKILL_DIR` or repository root).
- Architecture and design trade-offs: `references/architecture.md`
- Backend APIs, databases, transactions, migrations: `references/backend-and-data.md`
- Frontend state, accessibility, XSS, UI testing: `references/frontend-and-ux.md`
- Debugging, test strategy, code review: `references/debugging-and-qa.md`
- Authorized security assessment: `references/security-assessment.md`
- Language-specific rules (TS/JS, Python, PHP/Laravel, Go, Rust): `references/language-patterns.md`
- Final delivery checklist: `references/delivery-checklist.md`
- Working documents: `templates/` (`task-contract.md`, `verification-report.md`, `adr.md`, `code-review.md`, `issue-investigation.md`, `test-plan.md`, `threat-model.md`)

## Delivery report (required)

Always finish with:
1. **Changed** — files and behavior changed and why.
2. **Verification** — exact commands run and their exit results (`PASS` / `FAIL` / `NOT RUN` with reason).
3. **Risks & assumptions** — remaining risks, assumptions, and rollback/migration notes.
