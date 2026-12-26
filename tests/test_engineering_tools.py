#!/usr/bin/env python3
"""Unit and end-to-end tests for sync_rules.py, install.py, and gate.py (stdlib only)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))

import install as installer  # noqa: E402
import sync_rules  # noqa: E402


def make_git_repo(path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "Test"], check=True)


def run_gate(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "gate.py"), "--repo", str(repo), *args],
        capture_output=True, text=True, check=False,
    )


class CanonicalRulesTests(unittest.TestCase):
    def test_generated_files_in_sync(self) -> None:
        expected = sync_rules.render_all(REPO)
        for rel, content in expected.items():
            with self.subTest(file=rel):
                path = REPO / rel
                self.assertTrue(path.is_file(), f"missing generated file: {rel}")
                self.assertEqual(path.read_text(encoding="utf-8"), content)
        res = subprocess.run([sys.executable, str(SCRIPTS / "sync_rules.py"), "--check"], capture_output=True)
        self.assertEqual(res.returncode, 0)

    def test_skill_frontmatter_and_references_valid(self) -> None:
        text = (REPO / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        fm = text.split("---\n", 2)[1]
        keys = [line.split(":", 1)[0] for line in fm.strip().splitlines() if ":" in line]
        self.assertEqual(keys, ["name", "description"])
        desc_line = [line for line in fm.splitlines() if line.startswith("description:")][0]
        self.assertNotIn("<", desc_line)
        self.assertNotIn(">", desc_line)
        for rel in (
            "rules/core.md", "scripts/gate.py",
            "references/architecture.md", "references/backend-and-data.md",
            "references/frontend-and-ux.md", "references/debugging-and-qa.md",
            "references/security-assessment.md", "references/language-patterns.md",
            "references/delivery-checklist.md",
            "templates/adr.md", "templates/task-contract.md", "templates/verification-report.md",
        ):
            self.assertTrue((REPO / rel).is_file(), f"referenced file missing: {rel}")

    def test_custom_instructions_fit_1500_char_box(self) -> None:
        text = (REPO / "prompts" / "custom-instructions-1500.md").read_text(encoding="utf-8").strip()
        self.assertLessEqual(len(text), 1500)
        self.assertGreater(len(text), 1000)


class InstallerTests(unittest.TestCase):
    def test_preserves_existing_agents_md_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            original = "# My Project Rules\nAlways use pnpm, never npm.\n\n<!-- user note -->\n"
            (target / "AGENTS.md").write_text(original, encoding="utf-8")
            rc1 = installer.install_rules(target, ["claude", "codex", "cursor"], dry_run=False)
            self.assertEqual(rc1, 0)
            after_first = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertTrue(after_first.startswith(original))
            self.assertEqual(after_first.count(installer.BEGIN), 1)
            self.assertIn(".ditthtzyriness/references", after_first)
            self.assertTrue((target / "CLAUDE.md").is_file())
            self.assertTrue((target / ".cursor" / "rules" / "ditthtzyriness.mdc").is_file())
            self.assertTrue((target / ".ditthtzyriness" / "gate.py").is_file())

            rc2 = installer.install_rules(target, ["agents", "claude", "cursor"], dry_run=False)
            self.assertEqual(rc2, 0)
            after_second = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(after_second, after_first, "second install must be byte-identical")

    def test_refuses_to_clobber_foreign_cursor_rule_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            cursor_file = target / ".cursor" / "rules" / "ditthtzyriness.mdc"
            cursor_file.parent.mkdir(parents=True)
            cursor_file.write_text("foreign custom rules\n", encoding="utf-8")
            rc = installer.install_rules(target, ["cursor"], force=False)
            self.assertEqual(rc, 2)
            self.assertEqual(cursor_file.read_text(encoding="utf-8"), "foreign custom rules\n")
            rc_force = installer.install_rules(target, ["cursor"], force=True)
            self.assertEqual(rc_force, 0)
            self.assertIn(installer.BEGIN, cursor_file.read_text(encoding="utf-8"))

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            rc = installer.install_rules(target, ["claude"], dry_run=True)
            self.assertEqual(rc, 0)
            self.assertEqual(list(target.iterdir()), [])

    def test_opencode_json_merge_preserves_existing_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "opencode.json").write_text(json.dumps({"model": "provider/model-x", "theme": "dark"}))
            self.assertEqual(installer.install_rules(target, ["opencode"]), 0)
            self.assertEqual(installer.install_rules(target, ["opencode"]), 0)
            data = json.loads((target / "opencode.json").read_text())
            self.assertEqual(data["model"], "provider/model-x")
            self.assertEqual(data["theme"], "dark")
            self.assertEqual(data["instructions"].count("AGENTS.md"), 1)

    def test_skill_install_standalone_runs_bundled_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp) / "skills"
            skill_dir = installer.install_skill(parent)
            self.assertTrue((skill_dir / "SKILL.md").is_file())
            self.assertTrue((skill_dir / "rules" / "core.md").is_file())
            repo = Path(tmp) / "proj"
            repo.mkdir()
            (repo / "ok.py").write_text("x = 1\n")
            res = subprocess.run(
                [sys.executable, str(skill_dir / "scripts" / "gate.py"), "--repo", str(repo), "--run", "python3 -c 'pass'"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class GateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        make_git_repo(self.repo)
        (self.repo / ".gitignore").write_text(".env\n.engineering-gate/\n", encoding="utf-8")
        (self.repo / "src.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", ".gitignore", "src.py"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-qm", "init"], check=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def read_report(self) -> dict:
        return json.loads((self.repo / ".engineering-gate" / "report.json").read_text(encoding="utf-8"))

    def test_clean_repo_with_passing_command_passes(self) -> None:
        res = run_gate(self.repo, "--run", f"{sys.executable} -c 'pass'")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        rep = self.read_report()
        self.assertTrue(rep["passed"])
        self.assertEqual(rep["verification_commands_run"], 1)
        self.assertEqual(rep["commands"][0]["exit_code"], 0)

    def test_secret_is_blocked_and_never_written_to_logs(self) -> None:
        token = "ghp_" + "K7m9P2qR5tV8xY3bN6cL1sD4fG0hJ9kA2mQ7"
        (self.repo / "leak.py").write_text(f'token = "{token}"\n', encoding="utf-8")
        res = run_gate(self.repo)
        self.assertEqual(res.returncode, 1)
        self.assertNotIn(token, res.stdout)
        self.assertNotIn(token, res.stderr)
        report_text = (self.repo / ".engineering-gate" / "report.json").read_text()
        self.assertNotIn(token, report_text)
        self.assertIn("secret", report_text)

    def test_tracked_env_file_fails_but_gitignored_untracked_env_passes(self) -> None:
        (self.repo / ".env").write_text("LOCAL_DEV_ONLY=1\n", encoding="utf-8")
        self.assertEqual(run_gate(self.repo, "--quiet").returncode, 0)
        subprocess.run(["git", "-C", str(self.repo), "add", "-f", ".env"], check=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-qm", "bad env"], check=True)
        self.assertEqual(run_gate(self.repo, "--quiet").returncode, 1)

    def test_conflict_marker_fails(self) -> None:
        (self.repo / "src.py").write_text("<<<<<<< HEAD\nx = 1\n=======\nx = 2\n>>>>>>> branch\n", encoding="utf-8")
        self.assertEqual(run_gate(self.repo, "--quiet").returncode, 1)

    def test_failing_verification_command_cannot_be_reported_as_pass(self) -> None:
        res = run_gate(self.repo, "--run", f"{sys.executable} -c 'import sys; sys.exit(7)'")
        self.assertEqual(res.returncode, 1)
        rep = self.read_report()
        self.assertFalse(rep["passed"])
        self.assertEqual(rep["commands"][0]["exit_code"], 7)

    def test_staged_anti_cheat_rules(self) -> None:
        # Fixture strings are concatenated at runtime so this test file itself stays scanner-clean.
        focus_src = 'test' + '.only("works", () => {});\n'
        skip_src = 'test' + '.skip("later", () => {});\n'
        taut_src = "def test_x():\n    assert" + " True\n"

        (self.repo / "thing.test.ts").write_text(focus_src)
        subprocess.run(["git", "-C", str(self.repo), "add", "thing.test.ts"], check=True)
        self.assertEqual(run_gate(self.repo, "--staged", "--quiet").returncode, 1)

        (self.repo / "thing.test.ts").write_text(skip_src)
        subprocess.run(["git", "-C", str(self.repo), "add", "thing.test.ts"], check=True)
        self.assertEqual(run_gate(self.repo, "--staged", "--quiet").returncode, 1)

        (self.repo / "test_math.py").write_text(taut_src)
        subprocess.run(["git", "-C", str(self.repo), "add", "test_math.py"], check=True)
        self.assertEqual(run_gate(self.repo, "--staged", "--quiet").returncode, 1)

    def test_staged_suppression_requires_explicit_flag(self) -> None:
        (self.repo / "typed.ts").write_text("// @ts-" + "ignore\nconst x: number = 'oops';\n")
        subprocess.run(["git", "-C", str(self.repo), "add", "typed.ts"], check=True)
        self.assertEqual(run_gate(self.repo, "--staged", "--quiet").returncode, 1)
        self.assertEqual(run_gate(self.repo, "--staged", "--allow-suppressions", "--quiet").returncode, 0)

    def test_staged_does_not_flag_unstaged_secret_in_other_file(self) -> None:
        (self.repo / "clean.py").write_text("y = 2\n")
        subprocess.run(["git", "-C", str(self.repo), "add", "clean.py"], check=True)
        token = "ghp_" + "Z1xC4vB7nM0qW3eR6tY9uI2oP5aS8dF4gH"
        (self.repo / "unstaged_secret.py").write_text(f'k = "{token}"\n')
        self.assertEqual(run_gate(self.repo, "--staged", "--quiet").returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
