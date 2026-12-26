# Ditthtzyriness Engineering

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-blueviolet)](SKILL.md)
[![Zero Dependencies](https://img.shields.io/badge/Python-3.9%2B_stdlib_only-brightgreen)](scripts/gate.py)

**Strict, evidence-driven software engineering rules for every AI coding agent — Claude Code, Codex, Kimi Code, Cursor, Copilot, Gemini CLI, Windsurf, Cline, Roo Code, Kiro, OpenCode, Qwen Code, and chat models.**

Most AI coding setups fail in one of two ways:
1. **Polite, vague prompts** ("write clean code", "test carefully") that models follow only until a test fails or a deadline gets tight.
2. **Fragmented rules** — `.cursorrules` says one thing, `CLAUDE.md` says another, and `AGENTS.md` hasn't been touched in three months.

Ditthtzyriness Engineering solves both: **one canonical non-negotiable rulebook**, **auto-generated adapters** for 17+ AI tools, an **installer that never clobbers your existing project rules**, and an **executable quality gate** that enforces anti-cheat rules and verifies commands actually ran.

Maintainer: [Ditthtzyriness](https://github.com/Ditthtzyriness) • Zero pip/npm dependencies (Python 3 stdlib only) • Works offline and on Termux.

---

## What makes the rules strict

Rules use binding `MUST` / `MUST NOT` language — and the behaviors that matter most are backed by `gate.py`.

| Typical AI failure mode | Binding rule | Backed by gate check |
|---|---|---|
| Tests fail, so AI adds `test.skip`, `.only`, deletes tests, or lowers coverage | Forbidden. `--allow-skips` is not a fix. | `gate.py` fails on focused tests, staged skipped tests, and `assert True` / `expect(true).toBe(true)` |
| AI silences compiler errors with `any`, `@ts-ignore`, or `except Exception: pass` | Fix the type/design; suppressions require narrow justification | Added suppressions in staged diffs fail unless explicitly justified with `--allow-suppressions` |
| AI hardcodes a fallback API key or commits `.env` | Secrets only from env/secret manager; `.env.example` holds placeholders | Secret scanner masks output, never logs raw tokens, and flags tracked/staged real `.env` files |
| AI claims "all tests pass" after editing more files or never running tests | Re-verify after the **last** edit; report `NOT RUN` with exact command | `gate.py --run` executes your commands with timeouts and records exit codes + SHA-256 output hashes |
| AI fixes symptoms with sleeps, retries, or catching errors and returning `[]` | Root-cause protocol; mitigations must be labeled workarounds | Rules enforced via review templates and multi-agent Reviewer role |
| AI overwrites your `AGENTS.md` or another agent's work | Managed-block installer + disjoint file ownership in parallel agents | Covered by automated unit tests |

> **Honesty about evidence:** `gate.py` writes `.engineering-gate/report.json` as a transparent **local execution log** (commands, exit codes, durations, output SHA-256 hashes) — not a cryptographic attestation. Its value is deterministic execution and tamper-evident records across handoffs.

## Supported AI tools

### Generated native rule adapters (all produced from one source)

| AI tool | Native file | `--tool` key |
|---|---|---|
| Universal standard — OpenAI **Codex CLI**, **Kimi Code**, Jules, Amp, OpenHands | `AGENTS.md` | `agents` (aliases: `codex`, `kimi`) |
| **Claude Code** | `CLAUDE.md` | `claude` |
| **Gemini CLI** / Gemini Code Assist | `GEMINI.md` | `gemini` |
| **Qwen Code** | `QWEN.md` | `qwen` |
| **GitHub Copilot** (VS Code, coding agent, CLI) | `.github/copilot-instructions.md` | `copilot` |
| **Cursor** (`.mdc` with `alwaysApply: true`) | `.cursor/rules/ditthtzyriness.mdc` | `cursor` |
| **Windsurf Cascade** | `.windsurf/rules/ditthtzyriness.md` | `windsurf` |
| **Cline** | `.clinerules/ditthtzyriness.md` | `cline` |
| **Roo Code** | `.roo/rules/ditthtzyriness.md` | `roo` |
| **Kilo Code** | `.kilocode/rules/ditthtzyriness.md` | `kilocode` |
| **Kiro** steering (`inclusion: always`) | `.kiro/steering/ditthtzyriness.md` | `kiro` |
| **Continue** | `.continue/rules/ditthtzyriness.md` | `continue` |
| **Trae IDE** | `.trae/rules/ditthtzyriness.md` | `trae` |
| **JetBrains Junie** | `.junie/guidelines.md` | `junie` |
| **OpenCode** (`opencode.json` safe JSON merge) | `opencode.json` instructions array | `opencode` |
| **Aider** | `adapters/aider.conf.yml` snippet | manual merge (`read:` list) |

### Agent Skills (`SKILL.md`) compatible tools

Root `SKILL.md` (or `--skill-dir` installer) works with skill-aware runtimes such as **Claude Code**, **Kimi Code**, **Codex skills**, **Cursor skills**, **Gemini CLI extensions/skills**, **GitHub Copilot skills**, and generic skill loaders — plus Claude.ai skill upload when available on your plan.

### Chat apps and models without repo files

Use [`prompts/system-prompt.md`](prompts/system-prompt.md) for system/custom-prompt fields in ChatGPT, Claude, Gemini, DeepSeek, Qwen, OpenRouter, Ollama, or LM Studio — and [`prompts/custom-instructions-1500.md`](prompts/custom-instructions-1500.md) (≤1,500 characters, verified by unit test) for ChatGPT Custom Instructions.

## Quickstart

### 1. Install rules into an existing project (safe, non-destructive)

Clone or download this repo, then run its installer against your project:

```bash
# Preview exactly what would change (writes nothing)
python3 scripts/install.py --target /path/to/your-project --tool claude --tool cursor --dry-run

# Install for specific tools (idempotent)
python3 scripts/install.py --target /path/to/your-project --tool claude --tool codex --tool cursor

# Or install for every supported tool at once
python3 scripts/install.py --target /path/to/your-project --all

# List every supported tool key
python3 scripts/install.py --list
```

**What the installer does — and never does:**
- Copies shared playbooks, templates, and `gate.py` into `<project>/.ditthtzyriness/`.
- For shared files like `AGENTS.md` and `CLAUDE.md`: **appends or updates only a managed block** between `<!-- BEGIN ditthtzyriness-engineering ... -->` and `<!-- END ... -->`. Your existing project instructions outside that block stay byte-for-byte intact.
- For directory rule files like `.cursor/rules/ditthtzyriness.mdc`: uses a dedicated filename and **refuses to overwrite** a foreign file unless you pass `--force`.
- Merges `opencode.json` JSON keys safely (never overwrites `model`, providers, or other settings) and skips invalid JSON with a warning.

### 2. Install as an Agent Skill

```bash
# Claude Code (personal skills)
python3 scripts/install.py --skill-dir ~/.claude/skills

# Kimi Code / generic .agents/skills runtimes
python3 scripts/install.py --skill-dir ~/.agents/skills

# Project-local skill directory
python3 scripts/install.py --skill-dir /path/to/project/.claude/skills
```

The installed skill folder is self-contained: `SKILL.md`, `rules/core.md`, `references/`, `templates/`, and `scripts/gate.py`.

You can also package it into a portable `.skill` file (a ZIP archive with a single top-level skill folder) for upload UIs — `package_skill.py` or `zip` works.

### 3. Run the quality gate yourself (or have the AI run it)

```bash
# Inside a project where rules were installed:
python3 .ditthtzyriness/gate.py \
  --repo . \
  --run "npm run typecheck" \
  --run "npx vitest run" \
  --run "npm run build"

# Standalone from this repo without installing:
python3 scripts/gate.py --repo /path/to/project --run "pytest -q"

# Pre-commit mode: checks staged additions for secrets, conflict markers,
# focused/skipped tests, tautological assertions, and unapproved suppressions:
python3 scripts/gate.py --repo . --staged
```

Exit codes: `0` all checks passed • `1` gate failed • `2` setup/usage error.

Optional flags for real-world repos:
- `--strict-skips`: fail on skipped tests across the entire working tree (not only staged additions).
- `--allow-suppressions` / `--allow-tautologies`: explicit escape hatches for reviewed legacy baselines — passing these flags in an AI's terminal output is itself auditable.
- `--timeout N` and `--max-file-mb N`: adjust command timeout and large-file warning threshold.

**Optional pre-commit hook** (install yourself if you want hard commit blocking):

```bash
mkdir -p .git/hooks
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
exec python3 .ditthtzyriness/gate.py --repo . --staged --quiet
EOF
chmod +x .git/hooks/pre-commit
```

## Multi-agent / orchestrator mode

For multi-agent frameworks (or parallel subagents in Claude Code, Codex, Kimi, Cursor, etc.), use the role cards in [`prompts/roles/`](prompts/roles/) as system prompts:

| Role card | Purpose | Output contract |
|---|---|---|
| `architect.md` | Read-only design and task decomposition | Disjoint `files_allowed` per task, invariants, migration plan |
| `implementer.md` | Scoped implementation within owned files | `STATUS`, `FILES_CHANGED`, `CONTRACTS_TOUCHED`, `COMMANDS_RUN` |
| `debugger.md` | Root-cause investigation with experiments | Hypotheses eliminated, proven mechanism, failing-before test |
| `reviewer.md` | Independent QA gate that re-runs checks itself | `APPROVE` / `REQUEST_CHANGES` / `NEEDS_EVIDENCE` + independent exit codes |

Pair with templates in [`templates/`](templates/):
- `task-contract.md` — write acceptance criteria and non-goals before coding
- `adr.md` — record architecture trade-offs
- `issue-investigation.md` — structured root-cause log
- `test-plan.md` / `threat-model.md` — QA and security planning
- `code-review.md` / `verification-report.md` — standardized review and evidence handoffs

## Repository structure

```text
ditthtzyriness-engineering/
├── rules/core.md               # SINGLE SOURCE OF TRUTH — edit this for rule changes
├── SKILL.md                    # Agent Skill entry point (strict workflow)
├── AGENTS.md, CLAUDE.md, ...   # Generated adapters (do not edit directly)
├── references/                 # Deep playbooks loaded only when relevant
│   ├── architecture.md
│   ├── backend-and-data.md
│   ├── frontend-and-ux.md
│   ├── debugging-and-qa.md
│   ├── security-assessment.md
│   ├── language-patterns.md
│   └── delivery-checklist.md
├── templates/                  # 7 reusable working documents
├── prompts/                    # Universal system prompt, <=1500-char custom prompt, 4 role cards
├── adapters/                   # OpenCode & Aider config snippets
├── scripts/
│   ├── sync_rules.py           # Generates 19 adapter/prompt files; --check verifies zero drift
│   ├── install.py              # Safe managed-block installer + skill installer
│   └── gate.py                 # Deterministic gate + executed-command report
├── tests/                      # 16 unit and end-to-end tests (stdlib unittest)
└── ci/github-actions.yml       # Ready-to-move CI workflow template
```

### How drift prevention works

`rules/core.md` is the **only** file where shared rule text is authored. `scripts/sync_rules.py` renders `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `QWEN.md`, Cursor `.mdc`, Copilot, Windsurf, Cline, Roo, Kilo, Kiro, Continue, Trae, Junie, `prompts/system-prompt.md`, and `prompts/custom-instructions-1500.md` from it.

```bash
# After editing rules/core.md:
python3 scripts/sync_rules.py

# CI / pre-merge check (fails if any generated file is stale):
python3 scripts/sync_rules.py --check
```

## Customizing for your team or stack

1. **Team rules layer:** keep `AGENTS.md` or `CLAUDE.md` blocks generated by `install.py`, and write your team-specific rules *outside* the managed markers (or in `.ditthtzyriness/references/`). Precedence is explicit: user's direct instruction > project-specific rules outside the block > canonical rules.
2. **Language rules:** add concise, version-specific sections to `references/language-patterns.md` — only rules that prevent real bugs, with exact test/typecheck commands for that toolchain.
3. **Security pairing:** this skill sets the engineering and test discipline. For heavy-duty secret scanning with SARIF upload to GitHub Code Scanning and server log analysis, pair with [Ditthtzyriness/devsecops-guard](https://github.com/Ditthtzyriness/devsecops-guard).

## Development and tests

```bash
python3 -m py_compile scripts/*.py
python3 scripts/sync_rules.py --check
python3 -m unittest discover -s tests -v
python3 scripts/gate.py --repo . --run "python3 -m unittest discover -s tests -q"
```

To enable GitHub Actions CI on this repo, move `ci/github-actions.yml` to `.github/workflows/ci.yml` and push with a git credential that has the `workflow` scope.

## Security scope note

Security guidance in this repository is for defensive engineering and explicitly authorized assessments only. Rules forbid unauthorized access, out-of-scope probing, credential theft, data exfiltration, and destructive testing.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 ditthtzyriness.
