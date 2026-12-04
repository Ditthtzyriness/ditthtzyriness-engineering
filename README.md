# Ditthtzyriness Engineering

A practical Claude skill for disciplined, senior-level software engineering.

**Maintainer:** [ditthtzyriness](https://github.com/ditthtzyriness)

Ditthtzyriness Engineering gives Claude a consistent workflow for understanding unfamiliar codebases, designing maintainable solutions, implementing changes, debugging root causes, reviewing code, building QA coverage, and conducting authorized application-security assessments.

It is designed to improve engineering judgment—not merely generate more code.

## What it covers

- **Software engineering:** architecture, implementation, APIs, databases, frontend, backend, and maintainability.
- **Problem solving:** requirement analysis, trade-offs, decomposition, and evidence-based decisions.
- **Debugging:** reproduction, hypothesis testing, root-cause analysis, and regression prevention.
- **QA:** test strategy, edge cases, integration checks, code review, and release verification.
- **Performance and reliability:** profiling, observability, timeouts, retries, and resilience.
- **Cybersecurity:** secure coding, threat modeling, defensive review, and authorized penetration testing.
- **Delivery discipline:** diff review, honest verification, risk reporting, and deployment awareness.

## Installation

### Claude Code — project-level

Copy the skill folder into your repository:

```bash
mkdir -p .claude/skills
cp -R ditthtzyriness-engineering .claude/skills/
```

Expected layout:

```text
your-project/
└── .claude/
    └── skills/
        └── ditthtzyriness-engineering/
            ├── SKILL.md
            ├── README.md
            ├── references/
            └── templates/
```

Claude Code can then discover the skill from the project. Keep the skill in the repository if you want teammates to use the same workflow.

### Claude Code — personal installation

To make it available across your projects, copy the folder into:

```bash
~/.claude/skills/ditthtzyriness-engineering/
```

Create the parent directory if needed:

```bash
mkdir -p ~/.claude/skills
```

### Claude.ai

If your Claude plan/workspace supports custom Skills, package the skill folder as a ZIP and upload it through the Skills interface. Availability and interface labels can vary by account.

## How to use

The skill is intended to activate when a task matches its description. You can also request it explicitly in your prompt.

Examples:

```text
Use Ditthtzyriness Engineering. Inspect this repository first, identify its architecture,
then implement the feature with tests. Do not modify unrelated files.
```

```text
Debug this production-like failure. Reproduce it, trace the root cause,
add a regression test, and report exactly which checks you ran.
```

```text
Review this pull request as a senior engineer. Focus on correctness,
security, data integrity, performance, and missing tests. Rank findings by severity.
```

```text
Create an authorized security test plan for my staging application.
Scope: https://staging.example.test
Allowed: passive review and non-destructive tests.
Excluded: denial-of-service, social engineering, and production systems.
```

## Repository structure

```text
ditthtzyriness-engineering/
├── SKILL.md
├── README.md
├── references/
│   ├── architecture.md
│   ├── debugging-and-qa.md
│   ├── security-assessment.md
│   └── delivery-checklist.md
└── templates/
    ├── issue-investigation.md
    ├── test-plan.md
    ├── threat-model.md
    └── code-review.md
```

- `SKILL.md` contains the core behavior and workflow.
- `references/` contains deeper playbooks loaded only when relevant.
- `templates/` contains reusable working documents.

## Working principles

1. Inspect before editing.
2. Follow the repository's existing conventions.
3. Prefer the smallest correct and maintainable change.
4. Validate assumptions with code, tests, and documentation.
5. Treat security and data integrity as first-class requirements.
6. Never claim a command passed unless it was actually executed.
7. Explain risks and limitations clearly.

## Security note

Security testing must be limited to systems and environments for which you have explicit authorization. The skill is designed for defensive engineering and scoped assessments. It does not authorize testing a third-party target.

## Customization

You can adapt the skill to your team's stack by adding project-specific conventions to `SKILL.md` or creating focused reference files. Keep the core workflow general; put framework-specific rules in separate references so they do not overwhelm unrelated tasks.

## License

MIT. See [LICENSE](LICENSE).
