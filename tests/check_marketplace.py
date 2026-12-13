#!/usr/bin/env python3
"""Check the Claude plugin marketplace packaging at the repository root.

Run: python3 tests/check_marketplace.py     (exit 0 = all pass)

Checks
  1. `.claude-plugin/marketplace.json` parses and has name, owner, and plugins.
  2. Every plugin entry has a name and a relative source that resolves inside the repo.
  3. The plugin manifest at that source parses and uses the same name.
  4. Every skill under the plugin's `skills/` has a SKILL.md whose `name` equals its folder.
  5. The plugin README exists and is long enough for the directory listing.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILS: list[str] = []

RESERVED = {
    "claude-code-marketplace", "claude-code-plugins", "claude-plugins-official",
    "anthropic-marketplace", "anthropic-plugins", "agent-skills", "anthropic-agent-skills",
    "life-sciences", "knowledge-work-plugins", "claude-for-legal",
    "claude-for-financial-services", "financial-services-plugins", "first-party-plugins",
    "claude-tag-plugins", "claude-community", "claude-plugins-community", "healthcare",
}
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILS.append(msg)


def load_json(path: Path) -> dict:
    check(path.is_file(), f"exists: {path.relative_to(ROOT)}")
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        FAILS.append(f"{path.relative_to(ROOT)} is valid JSON: {exc}")
        return {}
    check(isinstance(data, dict), f"{path.relative_to(ROOT)} is a JSON object")
    return data if isinstance(data, dict) else {}


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip().strip("'\"")
    return fields


def test_marketplace() -> None:
    path = ROOT / ".claude-plugin/marketplace.json"
    data = load_json(path)
    name = data.get("name", "")
    check(bool(name), "marketplace has a name")
    check(NAME_RE.match(name) is not None, f"marketplace name is installable: {name!r}")
    check(name not in RESERVED, f"marketplace name is not reserved: {name!r}")
    owner = data.get("owner", {})
    check(isinstance(owner, dict) and bool(owner.get("name")), "marketplace owner.name is set")
    check(bool(data.get("description")), "marketplace has a description")
    plugins = data.get("plugins", [])
    check(isinstance(plugins, list) and len(plugins) > 0, "marketplace lists at least one plugin")

    for i, entry in enumerate(plugins if isinstance(plugins, list) else []):
        check(isinstance(entry, dict), f"plugins[{i}] is an object")
        if not isinstance(entry, dict):
            continue
        plugin_name = entry.get("name", "")
        check(bool(plugin_name), f"plugins[{i}] has a name")
        check(NAME_RE.match(plugin_name) is not None,
              f"plugins[{i}] name is installable: {plugin_name!r}")
        source = entry.get("source", "")
        check(isinstance(source, str) and bool(source),
              f"plugins[{i}] has a string source")
        if not isinstance(source, str) or not source:
            continue
        check(".." not in source, f"plugins[{i}] source has no '..': {source}")
        check(source.startswith("./"),
              f"plugins[{i}] source starts with './': {source}")
        check(source not in {".", "./"},
              f"plugins[{i}] source is a subdirectory, not the marketplace root "
              f"(claude.ai skips root-level plugins): {source}")
        plugin_root = (ROOT / source).resolve()
        check(plugin_root.is_dir() and plugin_root.is_relative_to(ROOT),
              f"plugins[{i}] source resolves inside the repo: {source}")
        check(not (plugin_root / "bin").is_dir(),
              f"plugins[{i}] has no top-level bin/ (claude.ai refuses such plugins)")
        manifest = load_json(plugin_root / ".claude-plugin/plugin.json")
        check(manifest.get("name") == plugin_name,
              f"plugins[{i}] plugin.json name matches the entry: "
              f"{manifest.get('name')!r} vs {plugin_name!r}")
        check(bool(manifest.get("version")), f"plugins[{i}] plugin.json has a version")
        check(bool(manifest.get("description")), f"plugins[{i}] plugin.json has a description")
        check(bool(manifest.get("license")), f"plugins[{i}] plugin.json has a license")

        skills_dir = plugin_root / "skills"
        skill_files = sorted(skills_dir.glob("*/SKILL.md"))
        check(bool(skill_files), f"plugins[{i}] has at least one skills/<name>/SKILL.md")
        for skill_md in skill_files:
            fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            check(fm is not None, f"{skill_md.relative_to(ROOT)} frontmatter parses")
            if fm is None:
                continue
            check(fm.get("name") == skill_md.parent.name,
                  f"{skill_md.relative_to(ROOT)} name matches folder "
                  f"({fm.get('name')!r} vs {skill_md.parent.name!r})")
            desc = fm.get("description", "")
            check(0 < len(desc) <= 1024,
                  f"{skill_md.relative_to(ROOT)} description is 1..1024 chars")

        agents_dir = plugin_root / "agents"
        if agents_dir.is_dir():
            for agent_md in sorted(agents_dir.glob("*.md")):
                if agent_md.name == "README.md":
                    continue
                fm = parse_frontmatter(agent_md.read_text(encoding="utf-8"))
                check(fm is not None,
                      f"{agent_md.relative_to(ROOT)} frontmatter parses")
                if fm is None:
                    continue
                check(fm.get("name") == agent_md.stem,
                      f"{agent_md.relative_to(ROOT)} name matches filename "
                      f"({fm.get('name')!r} vs {agent_md.stem!r})")
                check(bool(fm.get("description")),
                      f"{agent_md.relative_to(ROOT)} has a description")

        plugin_readme = plugin_root / "README.md"
        check(plugin_readme.is_file(),
              f"plugins[{i}] README.md exists in the plugin folder")
        if plugin_readme.is_file():
            text = re.sub(r"```.*?```", "", plugin_readme.read_text(encoding="utf-8"), flags=re.S)
            words = len(re.findall(r"\w+", text))
            check(words >= 40, f"plugins[{i}] README has at least 40 words ({words})")

    readme = ROOT / "README.md"
    check(readme.is_file(), "marketplace README.md exists")
    if readme.is_file():
        words = len(re.findall(r"\w+", re.sub(r"```.*?```", "", readme.read_text(encoding="utf-8"),
                                               flags=re.S)))
        check(words >= 40, f"marketplace README has at least 40 words ({words})")


def main() -> int:
    test_marketplace()
    for f in FAILS:
        print(f"FAIL {f}")
    print(f"{'PASS' if not FAILS else 'FAIL'} — {len(FAILS)} failed assertion(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
