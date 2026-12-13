#!/usr/bin/env python3
"""Package the skill as .zip and .skill (Agent Skills distribution).

`.skill` is the zip-based, single-file distribution format defined by Anthropic's skill packaging
tooling (https://github.com/anthropics/skills — skills/skill-creator/scripts/package_skill.py):
a ZIP whose entries are `<skill-name>/...`, preserving the skill folder's relative paths and
excluding build artifacts. It is not a renamed .md.

Usage: python3 tools/package.py [--out dist] [--root <skill dir>]

Produces:
  <out>/<name>.zip     - full source archive (includes docs, tests, agents)
  <out>/<name>.skill   - distributable skill package (references/templates/workflows/standards/agents/tools/tests + SKILL.md + README.md + LICENSE + THIRD-PARTY-NOTICES.md)
"""

from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

EXCLUDE_DIRS = {"__pycache__", "node_modules", ".git", "dist", ".check"}
EXCLUDE_FILES = {".DS_Store", ".pyc", "review.html"}
SKILL_PAYLOAD = [
    "SKILL.md", "README.md", "INSTALL.md", "LICENSE", "CHANGELOG.md", "STABILITY.md",
    "SKILL_CATALOG.md",
    "references", "templates", "workflows", "standards", "agents", "tools", "tests", "docs",
    "evals", "examples", "assets",
]


def excluded(rel: Path) -> bool:
    return bool(set(rel.parts) & EXCLUDE_DIRS) or rel.suffix in EXCLUDE_FILES or rel.name in EXCLUDE_FILES


def add_tree(zf: zipfile.ZipFile, root: Path, base: Path, name: str) -> int:
    n = 0
    for f in sorted(base.rglob("*")):
        if not f.is_file():
            continue
        arc = f.relative_to(root.parent)
        if excluded(f.relative_to(base)):
            continue
        zf.write(f, arc)
        n += 1
    return n


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    root = Path(args.root).resolve()
    name = root.name
    out = Path(args.out).resolve() if args.out else root.parent / "dist"
    out.mkdir(parents=True, exist_ok=True)

    zip_path = out / f"{name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        count = add_tree(zf, root, root, name)
    print(f"zip:   {zip_path} ({count} files, {zip_path.stat().st_size:,} bytes)")

    skill_path = out / f"{name}.skill"
    missing = [f for f in SKILL_PAYLOAD if not (root / f).exists()]
    if missing:
        print(f"ERROR missing payload: {missing}", file=sys.stderr)
        return 1
    with zipfile.ZipFile(skill_path, "w", zipfile.ZIP_DEFLATED) as zf:
        total = 0
        for item in SKILL_PAYLOAD:
            p = root / item
            if p.is_file():
                zf.write(p, f"{name}/{item}")
                total += 1
            else:
                total += add_tree(zf, root, p, name)
    print(f"skill: {skill_path} ({total} files, {skill_path.stat().st_size:,} bytes)")

    # integrity report
    with zipfile.ZipFile(skill_path) as zf:
        bad = zf.testzip()
        names = zf.namelist()
    print(f"test:  {'OK' if bad is None else 'CORRUPT ' + str(bad)} | "
          f"{len(names)} entries | root entries: {sorted({n.split('/')[0] for n in names})}")

    single = out / f"{name}-single.md"
    build_single(root, name, single)
    print(f"single: {single} ({single.stat().st_size:,} bytes)")
    return 0 if bad is None else 1


def build_single(root: Path, name: str, target: Path) -> None:
    """Flatten to one Markdown file for hosts that accept a single skill document.

    Inlines references/templates/workflows/standards/agents as appendices and rewrites relative
    links to in-document anchors. Lossy by nature (no separate files); the .skill archive stays the
    canonical distribution.
    """
    import re

    order = ["SKILL.md"] + sorted(
        str(p.relative_to(root)) for folder in ("standards", "references", "workflows", "templates", "agents")
        for p in (root / folder).rglob("*.md")
    )
    anchors: dict[str, str] = {}
    for rel in order:
        anchors[rel] = "file-" + re.sub(r"[^a-z0-9]+", "-", rel.lower()).strip("-")

    def rewrite(text: str, current: str) -> str:
        def repl(m: re.Match[str]) -> str:
            target = m.group(1)
            if target.startswith(("http", "#")):
                return m.group(0)
            path_part = target.split("#", 1)[0]
            resolved = (root / Path(current).parent / path_part).resolve()
            try:
                key = resolved.relative_to(root).as_posix()
            except ValueError:
                return m.group(0)
            if key in anchors:
                return f"](#{anchors[key]})"
            return m.group(0)
        return re.sub(r"\]\(([^)\s]+\.md(?:#[^)\s]*)?)\)", repl, text)

    skill = (root / "SKILL.md").read_text(encoding="utf-8")
    head, _, body = skill.partition("\n---\n")
    parts = [head + "\n---\n", rewrite(body, "SKILL.md")]
    for rel in order[1:]:
        text = (root / rel).read_text(encoding="utf-8")
        text = re.sub(r"^<!-- provenance:.*?-->\n", "", text, flags=re.S)
        text = re.sub(r"^# ", "### ", text, flags=re.M)
        parts.append(f'\n<a id="{anchors[rel]}"></a>\n\n## Appendix: {rel}\n\n{rewrite(text, rel)}')
    target.write_text("\n".join(parts).strip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
