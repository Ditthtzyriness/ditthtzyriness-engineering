#!/usr/bin/env python3
"""Install Ditthtzyriness Engineering rules or skill into a target project safely.

Rules mode never overwrites existing user instruction text: single-file targets
(AGENTS.md, CLAUDE.md, ...) are upserted inside managed HTML comment blocks, and
directory rule files use a dedicated filename and refuse foreign collisions.

Examples:
  python3 scripts/install.py --target /path/to/project --all
  python3 scripts/install.py --target . --tool claude --tool cursor --tool codex
  python3 scripts/install.py --list
  python3 scripts/install.py --skill-dir ~/.claude/skills
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

try:
    from sync_rules import GENERATED_NOTE
except ImportError:  # Support `from scripts import install` imports as well as direct CLI execution
    from scripts.sync_rules import GENERATED_NOTE

SRC_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR_NAME = ".ditthtzyriness"
BEGIN = "<!-- BEGIN ditthtzyriness-engineering (managed block; do not edit inside) -->"
END = "<!-- END ditthtzyriness-engineering -->"

TOOLS: Dict[str, str] = {
    "agents": "AGENTS.md — universal standard (Codex, Kimi Code, OpenCode, Jules, Amp, etc.)",
    "claude": "CLAUDE.md — Claude Code",
    "gemini": "GEMINI.md — Gemini CLI / Gemini Code Assist",
    "qwen": "QWEN.md — Qwen Code",
    "copilot": ".github/copilot-instructions.md — GitHub Copilot (VS Code, coding agent, CLI)",
    "cursor": ".cursor/rules/ditthtzyriness.mdc — Cursor (alwaysApply)",
    "windsurf": ".windsurf/rules/ditthtzyriness.md — Windsurf Cascade",
    "cline": ".clinerules/ditthtzyriness.md — Cline",
    "roo": ".roo/rules/ditthtzyriness.md — Roo Code",
    "kilocode": ".kilocode/rules/ditthtzyriness.md — Kilo Code",
    "kiro": ".kiro/steering/ditthtzyriness.md — Kiro steering (always included)",
    "continue": ".continue/rules/ditthtzyriness.md — Continue",
    "trae": ".trae/rules/ditthtzyriness.md — Trae IDE",
    "junie": ".junie/guidelines.md — JetBrains Junie",
    "opencode": "opencode.json — merges AGENTS.md and rules path into instructions array",
}

ALIASES = {"codex": "agents", "kimi": "agents", "openai-codex": "agents"}
# Tools whose canonical file is a single shared project file (use managed block merge).
MERGED_SINGLE_FILES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "QWEN.md", ".github/copilot-instructions.md", ".junie/guidelines.md"}


def _rel_for_key(key: str) -> Optional[str]:
    mapping = {
        "agents": "AGENTS.md",
        "claude": "CLAUDE.md",
        "gemini": "GEMINI.md",
        "qwen": "QWEN.md",
        "copilot": ".github/copilot-instructions.md",
        "cursor": ".cursor/rules/ditthtzyriness.mdc",
        "windsurf": ".windsurf/rules/ditthtzyriness.md",
        "cline": ".clinerules/ditthtzyriness.md",
        "roo": ".roo/rules/ditthtzyriness.md",
        "kilocode": ".kilocode/rules/ditthtzyriness.md",
        "kiro": ".kiro/steering/ditthtzyriness.md",
        "continue": ".continue/rules/ditthtzyriness.md",
        "trae": ".trae/rules/ditthtzyriness.md",
        "junie": ".junie/guidelines.md",
    }
    return mapping.get(key)


def canonical_tool(tool: str) -> Optional[str]:
    t = ALIASES.get(tool.lower(), tool.lower())
    return t if t in TOOLS else None


def upsert_managed_block(existing: str, block_body: str) -> Tuple[str, str]:
    block = f"{BEGIN}\n{block_body.rstrip()}\n{END}\n"
    if BEGIN in existing and END in existing:
        start = existing.index(BEGIN)
        end = existing.index(END, start) + len(END)
        new_text = existing[:start] + block.rstrip("\n") + existing[end:]
        return new_text, ("unchanged" if new_text == existing else "updated-block")
    if existing.strip():
        sep = "" if existing.endswith("\n\n") else ("\n" if existing.endswith("\n") else "\n\n")
        return existing + sep + block, "appended-block"
    return block, "created"


def install_docs_bundle(target: Path) -> Path:
    docs = target / DOCS_DIR_NAME
    docs.mkdir(parents=True, exist_ok=True)
    for sub in ("references", "templates"):
        src = SRC_ROOT / sub
        dst = docs / sub
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
    (docs / "rules").mkdir(exist_ok=True)
    shutil.copy2(SRC_ROOT / "rules" / "core.md", docs / "rules" / "core.md")
    (docs / "scripts").mkdir(exist_ok=True)
    shutil.copy2(SRC_ROOT / "scripts" / "gate.py", docs / "gate.py")
    return docs


def render_for_target(rel: str, docs_dir_name: str = DOCS_DIR_NAME) -> str:
    core = (SRC_ROOT / "rules" / "core.md").read_text(encoding="utf-8").rstrip() + "\n"
    core_target = core.replace("{{DOCS_ROOT}}", f"./{docs_dir_name}")
    if rel.endswith(".mdc"):
        frontmatter = (
            "---\n"
            "description: Strict senior software engineering rules (Ditthtzyriness Engineering)\n"
            "alwaysApply: true\n"
            "---\n\n"
        )
        return frontmatter + BEGIN + "\n" + core_target.rstrip() + "\n" + END + "\n"
    if rel.startswith(".kiro/steering/"):
        return "---\ninclusion: always\n---\n\n" + core_target
    if rel == "AGENTS.md":
        core_target += (
            f"\nExecutable gate: run `python3 {docs_dir_name}/gate.py --repo . --run \"<project test cmd>\"` "
            "to verify static hygiene and executed command exit codes.\n"
        )
    return GENERATED_NOTE + "\n\n" + core_target


def install_rules(target: Path, tool_keys: List[str], force: bool = False, dry_run: bool = False) -> int:
    target = target.resolve()
    target.mkdir(parents=True, exist_ok=True)
    selected: List[str] = []
    for raw in tool_keys:
        for part in raw.split(","):
            part = part.strip().lower()
            if not part:
                continue
            canon = canonical_tool(part)
            if not canon:
                print(f"error: unknown tool '{part}'. Run --list to see supported tools.", file=sys.stderr)
                return 2
            if canon not in selected:
                selected.append(canon)

    docs_dir = Path(DOCS_DIR_NAME)
    actions: List[str] = []
    conflicts = 0

    def write_file(path: Path, content: str) -> str:
        if path.is_file() and path.read_text(encoding="utf-8") == content:
            return "unchanged"
        if dry_run:
            return "would-write"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return "written"

    if selected and not dry_run:
        install_docs_bundle(target)

    for tool in selected:
        if tool == "opencode":
            cfg_path = target / "opencode.json"
            data = {}
            if cfg_path.is_file():
                try:
                    data = json.loads(cfg_path.read_text(encoding="utf-8"))
                except json.JSONDecodeError as exc:
                    print(f"warning: cannot safely merge invalid JSON in {cfg_path} ({exc}); skipped.", file=sys.stderr)
                    conflicts += 1
                    continue
                if not isinstance(data, dict):
                    conflicts += 1
                    continue
            instructions = data.get("instructions", [])
            if not isinstance(instructions, list):
                instructions = [instructions]
            for entry in ["AGENTS.md", f"{docs_dir}/rules/core.md"]:
                if entry not in instructions:
                    instructions.append(entry)
            data["instructions"] = instructions
            result = write_file(cfg_path, json.dumps(data, indent=2) + "\n")
            actions.append(f"opencode ({cfg_path}): {result}")
            continue

        rel = _rel_for_key(tool)
        if not rel:
            continue
        path = target / rel
        if rel in MERGED_SINGLE_FILES:
            existing = path.read_text(encoding="utf-8") if path.is_file() else ""
            block_body = render_for_target(rel).replace("{{DOCS_ROOT}}", f"./{docs_dir}")
            new_text, status = upsert_managed_block(existing, block_body)
            if status == "unchanged":
                actions.append(f"{tool} ({rel}): unchanged")
            elif dry_run:
                actions.append(f"{tool} ({rel}): would-{status}")
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(new_text, encoding="utf-8")
                actions.append(f"{tool} ({rel}): {status}")
        else:
            content = render_for_target(rel)
            if path.is_file():
                old = path.read_text(encoding="utf-8")
                if old != content and BEGIN not in old and not force:
                    actions.append(f"{tool} ({rel}): SKIPPED — foreign file exists (use --force to replace)")
                    conflicts += 1
                    continue
            result = write_file(path, content)
            actions.append(f"{tool} ({rel}): {result}")

    for line in actions:
        print(line)
    print(f"Dry run: docs bundle would be copied to {target / docs_dir}." if dry_run else f"Shared docs and gate installed in {target / docs_dir}.")
    return 2 if conflicts else 0


def install_skill(skill_parent: Path) -> Path:
    skill_parent.mkdir(parents=True, exist_ok=True)
    dst = skill_parent / "ditthtzyriness-engineering"
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC_ROOT / "SKILL.md", dst / "SKILL.md")
    for sub in ("rules", "references", "templates"):
        target_sub = dst / sub
        if target_sub.exists():
            shutil.rmtree(target_sub)
        shutil.copytree(SRC_ROOT / sub, target_sub, ignore=shutil.ignore_patterns("__pycache__"))
    (dst / "scripts").mkdir(exist_ok=True)
    shutil.copy2(SRC_ROOT / "scripts" / "gate.py", dst / "scripts" / "gate.py")
    print(f"Installed skill to {dst}")
    return dst


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", default=".", help="Target repository root (default: current directory)")
    parser.add_argument("--tool", action="append", default=[], help="Tool name (repeatable or comma-separated)")
    parser.add_argument("--all", action="store_true", help="Install for all supported rule-file tools")
    parser.add_argument("--list", action="store_true", help="List supported tools and exit")
    parser.add_argument("--skill-dir", help="Install as a skill into this skills directory (e.g. ~/.claude/skills)")
    parser.add_argument("--force", action="store_true", help="Replace conflicting standalone rule files")
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without writing")
    args = parser.parse_args(argv)

    if args.list:
        for key, desc in TOOLS.items():
            print(f"{key:12s} {desc}")
        print("Aliases: codex -> agents, kimi -> agents, openai-codex -> agents")
        return 0
    if args.skill_dir:
        install_skill(Path(args.skill_dir).expanduser().resolve())
        return 0

    tools = list(args.tool)
    if args.all:
        tools.extend(k for k in TOOLS if k not in tools)
    if not tools:
        print("error: specify --tool, --all, --skill-dir, or --list.", file=sys.stderr)
        return 2
    return install_rules(Path(args.target), tools, force=args.force, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
