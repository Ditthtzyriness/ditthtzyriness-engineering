#!/usr/bin/env python3
"""Deterministic engineering gate for AI-assisted repositories (stdlib only).

Enforces what rules text alone cannot prove:
  - no secrets/private keys committed or added in staged diffs (masked output only)
  - no merge-conflict markers
  - no focused test runs (.only / fit / fdescribe) that silently skip the rest of the suite
  - optional strict bans on skipped tests, tautological assertions, and type/lint suppressions
  - executes required test/lint/build commands with a timeout and records real exit codes
  - writes a hashed execution report (.engineering-gate/report.json)

Exit codes: 0 = gate passed, 1 = gate failed, 2 = usage/setup error.

Note: report.json is a local execution log for transparency, not a cryptographic attestation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.0.0"
EXIT_OK, EXIT_FAIL, EXIT_ERROR = 0, 1, 2

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".venv", "venv", "__pycache__",
             ".engineering-gate", ".ditthtzyriness", ".next", ".cache", "target", "coverage"}
IGNORE_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".tar", ".gz", ".woff", ".woff2",
    ".ttf", ".mp3", ".mp4", ".sqlite", ".db", ".bin", ".so", ".dll", ".pyc", ".lock",
}
IGNORE_NAMES = {"package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "Cargo.lock", "composer.lock"}

SECRET_RULES = [
    ("GATE-SEC-001", "Private key block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("GATE-SEC-002", "GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,}")),
    ("GATE-SEC-003", "LLM API key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{24,}")),
    ("GATE-SEC-004", "AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GATE-SEC-005", "Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("GATE-SEC-006", "Payment/webhook secret", re.compile(r"\b(?:sk_live_|rk_live_|whsec_|Mid-server-|SB-Mid-server-)[A-Za-z0-9_-]{16,}")),
    ("GATE-SEC-007", "Slack/Discord webhook", re.compile(r"https://(?:hooks\.slack\.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+|(?:discord|discordapp)\.com/api/webhooks/\d+/[A-Za-z0-9_-]+)")),
]

FOCUS_RE = re.compile(r"(?:\b(?:fit|fdescribe)\s*\(|\b(?:describe|it|test)\.only\s*\(|\b(?:pytest\.mark\.focus)|\b(?:FTest|FDescribe))")
SKIP_TEST_RE = re.compile(
    r"(?:\b(?:describe|it|test)\.(?:skip|todo)\s*\(|\bxit\s*\(|\bxdescribe\s*\(|\bfit\s*\(|\bfdescribe\s*\(|\bpytest\.mark\.skip|\b@unittest\.skip|\b@Disabled\b|\btest\.skip\s*\()"
)
TAUTOLOGY_RE = re.compile(
    r"(?:\bassert\s+(?:True|true|1)\b|\bself\.assertTrue\(True\)|\bexpect\(\s*(?:true|1)\s*\)\s*\.to(?:Be|Equal)\(\s*(?:true|1)\s*\))"
)
SUPPRESSION_RE = re.compile(r"(?:@ts-ignore|@ts-nocheck|\beslint-disable\b|#\s*type:\s*ignore\b|#\s*noqa(?::|$)|\bnoqa\s*$)", re.IGNORECASE)
CONFLICT_RE = re.compile(r"^(?:<{7}|={7}|>{7})(?:\s|$)")
PLACEHOLDER_HINTS = ("example", "sample", "dummy", "placeholder", "changeme", "replace_me", "your_", "xxxxxxxx", "redacted", "fake_", "mock_")

TEST_PATH_RE = re.compile(r"(?:test|spec|__tests__)", re.IGNORECASE)
CONTROL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def mask(value: str) -> str:
    if len(value) <= 10:
        return "*" * len(value)
    return value[:4] + "*" * min(12, len(value) - 8) + value[-4:]


def sanitize(text: str, limit: int = 300) -> str:
    cleaned = CONTROL_RE.sub("?", text)
    for _, _, pattern in SECRET_RULES:
        cleaned = pattern.sub(lambda m: mask(m.group(0)), cleaned)
    return cleaned[:limit]


def shannon_entropy(value: str) -> float:
    if not value:
        return 0.0
    counts: Dict[str, int] = {}
    for ch in value:
        counts[ch] = counts.get(ch, 0) + 1
    total = len(value)
    return -sum((c / total) * math.log2(c / total) for c in counts.values())


ASSIGNMENT_RE = re.compile(
    r"""(?i)\b(?:api_?key|secret_?key|auth_?token|access_?token|client_?secret)\s*[:=]\s*["']([A-Za-z0-9_./+=-]{20,})["']"""
)


def find_secrets_in_line(line: str) -> List[Tuple[str, str, str]]:
    hits: List[Tuple[str, str, str]] = []
    for rule_id, label, pattern in SECRET_RULES:
        for m in pattern.finditer(line):
            secret = m.group(0)
            low = secret.lower()
            if any(h in low for h in PLACEHOLDER_HINTS):
                continue
            if len(set(secret)) <= 4:
                continue
            hits.append((rule_id, label, secret))
    for m in ASSIGNMENT_RE.finditer(line):
        candidate = m.group(1)
        low = candidate.lower()
        if any(h in low for h in PLACEHOLDER_HINTS):
            continue
        if shannon_entropy(candidate) >= 4.3:
            hits.append(("GATE-SEC-ENT", "High-entropy credential assignment", candidate))
    return hits


def git_ok(repo: Path) -> bool:
    res = subprocess.run(["git", "-C", str(repo), "rev-parse", "--is-inside-work-tree"],
                         capture_output=True, text=True, check=False)
    return res.returncode == 0 and res.stdout.strip() == "true"


def list_files(repo: Path) -> List[Path]:
    if git_ok(repo):
        res = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             capture_output=True, text=True, check=False)
        rels = [r for r in res.stdout.split("\x00") if r]
        return [repo / r for r in sorted(set(rels))]
    found: List[Path] = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            found.append(Path(root) / name)
    return found


def staged_added_lines(repo: Path) -> Tuple[List[Tuple[str, int, str]], List[str]]:
    res = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--unified=0", "--no-color", "--diff-filter=ACMR"],
                         capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip() or "git diff --cached failed")
    entries: List[Tuple[str, int, str]] = []
    touched: set[str] = set()
    current_file = "unknown"
    line_no = 0
    in_hunk = False
    for raw in res.stdout.splitlines():
        if raw.startswith("+++ b/"):
            current_file = raw[6:]
            touched.add(current_file)
            in_hunk = False
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            line_no = int(m.group(1)) if m else 1
            in_hunk = True
        elif in_hunk and raw.startswith("+"):
            entries.append((current_file, line_no, raw[1:]))
            line_no += 1
        elif in_hunk and raw.startswith(" "):
            line_no += 1
    return entries, sorted(touched)


def is_test_path(rel: str) -> bool:
    return bool(re.search(
        r"(?:^|/)(?:__tests__|tests?)/|(?:^|/)(?:test_.*\.py|.*_test\.py|.*\.(?:test|spec)\.[cm]?[jt]sx?)$",
        rel,
        re.IGNORECASE,
    ))


def is_scannable(path: Path) -> bool:
    if path.name in IGNORE_NAMES or path.suffix.lower() in IGNORE_EXTS:
        return False
    if path.name.startswith(".env") and path.name != ".env.example":
        return True
    try:
        return path.is_file() and path.stat().st_size <= 2 * 1024 * 1024
    except OSError:
        return False


def exclude_output(repo: Path, out_dir: Path) -> None:
    git_dir = repo / ".git"
    if not git_dir.is_dir():
        return
    try:
        rel = out_dir.resolve().relative_to(repo.resolve()).as_posix() + "/"
    except ValueError:
        return
    exclude = git_dir / "info" / "exclude"
    try:
        existing = exclude.read_text(encoding="utf-8") if exclude.is_file() else ""
        if rel not in existing.splitlines():
            with exclude.open("a", encoding="utf-8") as fh:
                if existing and not existing.endswith("\n"):
                    fh.write("\n")
                fh.write(rel + "\n")
    except OSError:
        pass


def _is_git_ignored(repo: Path, rel: str) -> bool:
    res = subprocess.run(["git", "-C", str(repo), "check-ignore", "-q", "--", rel], check=False)
    return res.returncode == 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo", default=".", help="Repository root (default: .)")
    p.add_argument("--staged", action="store_true", help="Scan staged Git additions (pre-commit mode)")
    p.add_argument("--run", action="append", default=[], help="Verification command to execute (repeatable)")
    p.add_argument("--timeout", type=int, default=600, help="Timeout per --run command in seconds (default: 600)")
    p.add_argument("--strict-skips", action="store_true", help="Fail on skipped tests in full working-tree scan (always checked in --staged)")
    p.add_argument("--allow-suppressions", action="store_true", help="Allow added type/lint suppression comments")
    p.add_argument("--allow-tautologies", action="store_true", help="Allow tautological assertions (for legacy baselines)")
    p.add_argument("--max-file-mb", type=int, default=5, help="Flag tracked files larger than N MB (default: 5)")
    p.add_argument("--out-dir", help="Report directory (default: <repo>/.engineering-gate)")
    p.add_argument("--quiet", action="store_true")
    args = p.parse_args(argv)

    if args.timeout <= 0 or args.max_file_mb <= 0:
        print("error: --timeout and --max-file-mb must be positive", file=sys.stderr)
        return EXIT_ERROR

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"error: repo not found: {repo}", file=sys.stderr)
        return EXIT_ERROR

    out_dir = Path(args.out_dir).resolve() if args.out_dir else repo / ".engineering-gate"
    out_dir.mkdir(parents=True, exist_ok=True)
    exclude_output(repo, out_dir)

    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []
    files_checked = 0

    env_names_ok = {".env.example", ".env.sample", ".env.template"}
    try:
        is_git = git_ok(repo)
        if args.staged and not is_git:
            print("error: --staged requires a Git repository", file=sys.stderr)
            return EXIT_ERROR

        check_entries: List[Tuple[str, int, str]] = []
        if args.staged:
            check_entries, touched = staged_added_lines(repo)
            files_checked = len(touched)
            staged_files = subprocess.run(["git", "-C", str(repo), "diff", "--cached", "--name-only", "-z", "--diff-filter=ACR"],
                                          capture_output=True, text=True, check=False).stdout.split("\x00")
            for rel in staged_files:
                name = Path(rel).name if rel else ""
                if name.startswith(".env") and name not in env_names_ok:
                    errors.append({"type": "env-file-committed", "file": rel, "line": 1,
                                   "detail": "Real .env file is staged; commit .env.example placeholders instead."})
        else:
            for path in [f for f in list_files(repo) if is_scannable(f)]:
                rel = path.relative_to(repo).as_posix()
                name = path.name
                if name.startswith(".env") and name not in env_names_ok:
                    tracked = subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", "--", rel],
                                             capture_output=True, check=False).returncode == 0 if is_git else False
                    if tracked:
                        errors.append({"type": "env-file-tracked", "file": rel, "line": 1,
                                       "detail": "A real .env file is tracked by Git. Remove from index and rotate any real secrets."})
                try:
                    text = path.read_text(encoding="utf-8")
                except (UnicodeDecodeError, OSError):
                    continue
                files_checked += 1
                for idx, line in enumerate(text.splitlines(), start=1):
                    check_entries.append((rel, idx, line))

        for rel, line_no, line in check_entries:
            for rule_id, label, secret in find_secrets_in_line(line):
                errors.append({"type": "secret", "rule": rule_id, "label": label, "file": rel, "line": line_no,
                               "masked_match": mask(secret)})
            if CONFLICT_RE.match(line):
                errors.append({"type": "conflict-marker", "file": rel, "line": line_no, "detail": "Merge conflict marker found."})
            if is_test_path(rel):
                if FOCUS_RE.search(line):
                    errors.append({"type": "focused-test", "file": rel, "line": line_no,
                                   "detail": "Focused test marker disables other tests in the suite."})
                elif (args.staged or args.strict_skips) and SKIP_TEST_RE.search(line):
                    errors.append({"type": "skipped-test", "file": rel, "line": line_no,
                                   "detail": "Skipped/todo test added (or --strict-skips enabled). Do not hide failing tests."})
                if not args.allow_tautologies and TAUTOLOGY_RE.search(line):
                    errors.append({"type": "tautological-assertion", "file": rel, "line": line_no,
                                   "detail": "Assertion cannot fail; assert real behavior."})
            if SUPPRESSION_RE.search(line):
                if args.staged and not args.allow_suppressions:
                    errors.append({"type": "suppression-comment", "file": rel, "line": line_no,
                                   "detail": "Type/lint suppression added in staged diff (pass --allow-suppressions only with justification)."})
                else:
                    warnings.append({"type": "suppression-comment", "file": rel, "line": line_no,
                                     "detail": "Type/lint suppression comment; verify narrow justification."})

        if not args.staged:
            for path in list_files(repo):
                if path.name in IGNORE_NAMES or path.suffix.lower() in IGNORE_EXTS:
                    continue
                try:
                    size_mb = path.stat().st_size / (1024 * 1024)
                except OSError:
                    continue
                if size_mb > args.max_file_mb and path.suffix.lower() not in IGNORE_EXTS:
                    rel = path.relative_to(repo).as_posix()
                    if ".engineering-gate" not in rel:
                        warnings.append({"type": "large-file", "file": rel, "size_mb": round(size_mb, 2)})

    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ERROR

    command_results: List[Dict[str, Any]] = []
    for cmd in args.run:
        start = time.monotonic()
        timed_out = False
        try:
            proc = subprocess.run(cmd, shell=True, cwd=str(repo), capture_output=True, text=True,
                                  timeout=args.timeout, check=False)
            exit_code = proc.returncode
            output = (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            exit_code = 124
            out_part = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err_part = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            output = out_part + err_part + f"\n[gate] timed out after {args.timeout}s\n"
        duration_ms = int((time.monotonic() - start) * 1000)
        digest = hashlib.sha256(output.encode("utf-8", errors="replace")).hexdigest()
        lines = output.splitlines()
        command_results.append({
            "command": cmd,
            "exit_code": exit_code,
            "timed_out": timed_out,
            "passed": (not timed_out and exit_code == 0),
            "duration_ms": duration_ms,
            "output_lines": len(lines),
            "output_sha256": digest,
            "output_tail": [sanitize(s, 200) for s in lines[-5:]],
        })

    static_passed = not errors
    commands_passed = all(c["passed"] for c in command_results)
    passed = static_passed and commands_passed

    report = {
        "tool": "ditthtzyriness-engineering-gate",
        "version": VERSION,
        "evidence_type": "local-execution-log (not cryptographic attestation)",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repo": str(repo),
        "mode": "staged" if args.staged else "working-tree",
        "passed": passed,
        "files_checked": files_checked,
        "static_errors": len(errors),
        "warnings": len(warnings),
        "error_details": errors,
        "warning_details": warnings,
        "commands": command_results,
        "verification_commands_run": len(command_results),
        "note": "No --run commands supplied: only static hygiene checks were verified." if not args.run else "",
    }
    report_path = out_dir / "report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")

    if not args.quiet:
        print(f"=== engineering-gate ({report['mode']}) ===")
        print(f"Files checked : {files_checked}")
        print(f"Static errors : {len(errors)} | warnings: {len(warnings)}")
        for e in errors[:30]:
            loc = f"{e.get('file')}:{e.get('line')}"
            detail = e.get("masked_match") or e.get("type")
            print(f"  ERROR [{e['type']}] {loc} -> {detail}")
        for c in command_results:
            status = "PASS" if c["passed"] else ("TIMEOUT" if c["timed_out"] else "FAIL")
            print(f"  CMD {status} (exit={c['exit_code']}, {c['duration_ms']}ms): {c['command']}")
        if not args.run:
            print("Note: no --run commands supplied; test/lint/build execution was NOT verified.")
        print(f"GATE          : {'PASS' if passed else 'FAIL'}")
        print(f"Report        : {report_path}")

    return EXIT_OK if passed else EXIT_FAIL


if __name__ == "__main__":
    sys.exit(main())
