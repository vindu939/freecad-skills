#!/usr/bin/env python3
"""Validate the dual Codex/Claude FreeCAD plugin marketplace bundle."""

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "freecad-production-suite"
EXPECTED_SKILLS = {
    "freecad-production-workflow",
    "freecad-parametric-modeling",
    "freecad-component-sourcing",
    "freecad-assembly-engineering",
    "freecad-robotics-mechanism-engineering",
    "freecad-engineering-analysis-and-optimization",
    "freecad-production-bom-and-configuration",
    "freecad-dfm-review",
    "freecad-manufacturing-planning-and-material-optimization",
    "freecad-reliability-and-risk",
    "freecad-cam-planning",
    "freecad-release-validation",
    "freecad-tolerance-metrology-and-process-capability",
    "freecad-additive-manufacturing-engineering",
    "freecad-robot-motion-dynamics-and-validation",
    "freecad-assembly-visualization-and-work-instructions",
}
SEMVER = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")


def load(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: {exc}")
        return {}


def validate():
    errors = []
    codex = load(PLUGIN / ".codex-plugin" / "plugin.json", errors)
    claude = load(PLUGIN / ".claude-plugin" / "plugin.json", errors)
    codex_market = load(ROOT / ".agents" / "plugins" / "marketplace.json", errors)
    claude_market = load(ROOT / ".claude-plugin" / "marketplace.json", errors)

    for label, manifest in (("Codex", codex), ("Claude", claude)):
        if manifest.get("name") != "freecad-production-suite":
            errors.append(f"{label} manifest name must be freecad-production-suite")
        if not SEMVER.fullmatch(str(manifest.get("version", ""))):
            errors.append(f"{label} manifest version must be strict semver")
        if not manifest.get("description"):
            errors.append(f"{label} manifest description is required")
        if not manifest.get("author", {}).get("name"):
            errors.append(f"{label} manifest author.name is required")
        if manifest.get("skills") != "./skills/":
            errors.append(f"{label} manifest must point skills to ./skills/")

    if codex.get("version") != claude.get("version"):
        errors.append("Codex and Claude plugin versions must match")
    if codex.get("description") != claude.get("description"):
        errors.append("Codex and Claude plugin descriptions must match")

    codex_entries = codex_market.get("plugins", [])
    if codex_market.get("name") != "cad-skills" or len(codex_entries) != 1:
        errors.append("Codex marketplace must contain one cad-skills entry")
    else:
        entry = codex_entries[0]
        if entry.get("name") != "freecad-production-suite":
            errors.append("Codex marketplace plugin name mismatch")
        source = entry.get("source", {})
        if source.get("source") != "local" or source.get("path") != "./plugins/freecad-production-suite":
            errors.append("Codex marketplace source must be the bundled local plugin")
        if entry.get("policy", {}).get("installation") != "AVAILABLE":
            errors.append("Codex installation policy must be AVAILABLE")
        if entry.get("policy", {}).get("authentication") not in {"ON_INSTALL", "ON_USE"}:
            errors.append("Codex authentication policy is invalid")
        if not entry.get("category"):
            errors.append("Codex marketplace category is required")

    claude_entries = claude_market.get("plugins", [])
    if claude_market.get("name") != "cad-skills" or len(claude_entries) != 1:
        errors.append("Claude marketplace must contain one cad-skills entry")
    else:
        entry = claude_entries[0]
        if entry.get("name") != "freecad-production-suite":
            errors.append("Claude marketplace plugin name mismatch")
        if entry.get("source") != "./plugins/freecad-production-suite":
            errors.append("Claude marketplace source must be the bundled plugin")
        if entry.get("version") != claude.get("version"):
            errors.append("Claude marketplace and plugin versions must match")

    skill_dirs = {path.parent.name for path in (PLUGIN / "skills").glob("*/SKILL.md")}
    if skill_dirs != EXPECTED_SKILLS:
        errors.append(f"skill set mismatch: expected {sorted(EXPECTED_SKILLS)}, got {sorted(skill_dirs)}")
    for skill_name in sorted(EXPECTED_SKILLS):
        skill_file = PLUGIN / "skills" / skill_name / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{skill_name}: missing SKILL.md")
            continue
        text = skill_file.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            errors.append(f"{skill_name}: missing YAML frontmatter")
        if f"name: {skill_name}\n" not in text:
            errors.append(f"{skill_name}: frontmatter name does not match folder")
        if "\ndescription:" not in text:
            errors.append(f"{skill_name}: frontmatter description is required")
        frontmatter = text.split("---", 2)[1] if text.startswith("---\n") else ""
        keys = {
            line.split(":", 1)[0].strip()
            for line in frontmatter.splitlines()
            if ":" in line and not line.startswith((" ", "\t"))
        }
        unsupported = keys - {"name", "description", "license", "allowed-tools", "metadata"}
        if unsupported:
            errors.append(f"{skill_name}: unsupported Codex frontmatter keys {sorted(unsupported)}")
        if "Runtime compatibility:" not in text:
            errors.append(f"{skill_name}: body runtime compatibility statement is required")
        agent_metadata = PLUGIN / "skills" / skill_name / "agents" / "openai.yaml"
        if not agent_metadata.is_file():
            errors.append(f"{skill_name}: missing Codex agents/openai.yaml metadata")
        eval_file = PLUGIN / "skills" / skill_name / "evals" / "evals.json"
        eval_data = load(eval_file, errors)
        if eval_data.get("skill_name") != skill_name:
            errors.append(f"{skill_name}: eval skill_name mismatch")
        if len(eval_data.get("evals", [])) < 3:
            errors.append(f"{skill_name}: at least three eval cases are required")
        scripts = list((PLUGIN / "skills" / skill_name / "scripts").glob("*.py"))
        if scripts:
            if not list((PLUGIN / "skills" / skill_name / "tests").glob("run_*tests.py")):
                errors.append(f"{skill_name}: validator regression tests are required")

    for path in ROOT.rglob("*.json"):
        load(path, errors)

    for path in (ROOT / "dist").rglob("__pycache__"):
        if path.is_dir():
            errors.append(f"{path.relative_to(ROOT)} must not be packaged")

    for path in ROOT.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".json", ".md", ".yaml", ".yml", ".py", ".sh"}:
            if ("[" + "TODO:") in path.read_text(encoding="utf-8", errors="replace"):
                errors.append(f"{path.relative_to(ROOT)} contains a TODO placeholder")

    return errors


if __name__ == "__main__":
    failures = validate()
    report = {"verdict": "PASS" if not failures else "FAIL", "errors": failures}
    print(json.dumps(report, indent=2))
    sys.exit(0 if not failures else 2)
