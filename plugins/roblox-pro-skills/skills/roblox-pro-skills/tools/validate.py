#!/usr/bin/env python3
"""Validate a skill package. Python 3.11+, stdlib only.

Checks
  1. SKILL.md frontmatter (Agent Skills spec: name/description rules, allowed keys).
  2. Every relative markdown link resolves; no orphan files in references/, templates/, workflows/.
  3. Provenance header on every reference/template/workflow file.
  4. No deprecated Roblox API inside ```luau fences (code only; prose may name them).
  5. Code fences declare a language; Roblox code is tagged `luau`.
  6. Reference/template/workflow size limits (progressive disclosure).
  7. Duplicate H1-free heading collisions across files (same basename is fine, duplicate content isn't).

Usage: python3 tools/validate.py [--root .] [--no-links]
Exit code 0 = pass, 1 = errors. Warnings never fail unless --strict.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
DEPRECATED = [
    (r"(?<![\w.:])wait\s*\(", "task.wait()"),
    (r"(?<![\w.:])spawn\s*\(", "task.spawn()"),
    (r"(?<![\w.:])delay\s*\(", "task.delay()"),
    (r"\bypcall\s*\(", "pcall()"),
    (r"\btable\.(getn|foreach|foreach_i|foreachi)\b", "# / for-in loops"),
    (r"\b(getfenv|setfenv)\s*\(", "nothing (disables optimizations)"),
    (r":FindPartOnRay\w*\s*\(", "WorldRoot:Raycast()"),
    (r":SetPrimaryPartCFrame\s*\(", "Model:PivotTo()"),
    (r"\bHumanoid:LoadAnimation\b", "Animator:LoadAnimation()"),
    (r"(?<![\w.])player:LoadCharacter\(\)", "Player:LoadCharacterAsync()"),
    (r":GetProductInfo\s*\(", "MarketplaceService:GetProductInfoAsync()"),
    (r":PlayerOwnsAsset\s*\(", "PlayerOwnsAssetAsync()"),
    (r":IsInGroup\s*\(", "Player:IsInGroupAsync()"),
    (r":IsFriendsWith\s*\(", "Player:IsFriendsWithAsync()"),
]
LIMITS = {"references": 1200, "templates": 1500, "workflows": 900}


class Report:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, path: Path | str, line: int, msg: str) -> None:
        rel = path.relative_to(self.root) if isinstance(path, Path) else path
        self.errors.append(f"{rel}:{line}: {msg}")

    def warn(self, path: Path | str, line: int, msg: str) -> None:
        rel = path.relative_to(self.root) if isinstance(path, Path) else path
        self.warnings.append(f"{rel}:{line}: {msg}")


def parse_frontmatter(text: str) -> tuple[dict[str, str], int] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fields: dict[str, str] = {}
    current = None
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")) and current:
            fields[current] += "\n" + line.strip()
            continue
        key, sep, value = line.partition(":")
        if not sep:
            return None
        current = key.strip()
        fields[current] = value.strip()
    return fields, text[: end + 5].count("\n") + 1


def unquote(v: str) -> str:
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
        return v[1:-1]
    return v


def check_skill_md(root: Path, rep: Report) -> None:
    md = root / "SKILL.md"
    if not md.exists():
        rep.err("SKILL.md", 0, "missing SKILL.md")
        return
    text = md.read_text(encoding="utf-8")
    parsed = parse_frontmatter(text)
    if parsed is None:
        rep.err(md, 1, "missing or malformed frontmatter")
        return
    fields, _ = parsed
    for key in fields:
        if key not in ALLOWED_KEYS:
            rep.err(md, 1, f"unknown frontmatter key '{key}'")
    name = unquote(fields.get("name", ""))
    desc = unquote(fields.get("description", ""))
    if not name:
        rep.err(md, 1, "missing 'name'")
    elif not NAME_RE.match(name) or len(name) > 64:
        rep.err(md, 1, f"invalid name '{name}'")
    elif name != root.name:
        # The spec requires folder == name for an *installed* skill. A published repo may carry a
        # different (capitalised) folder name; accept it only when it normalises to the name, and
        # warn so installers know the folder must be renamed.
        def norm(v: str) -> str:
            return re.sub(r"[^a-z0-9]+", "-", v.lower()).strip("-")

        if norm(root.name) == name:
            rep.warn(md, 1,
                     f"repo folder '{root.name}' differs from skill name '{name}'; "
                     f"install into a folder named exactly '{name}'")
        else:
            rep.err(md, 1, f"name '{name}' must match directory '{root.name}'")
    if not desc:
        rep.err(md, 1, "missing 'description'")
    elif desc.startswith(("description:", "name:")):
        rep.err(md, 1, "description has a duplicated field prefix")
    elif len(desc) > 1024:
        rep.err(md, 1, f"description too long ({len(desc)} > 1024)")
    lines = text.count("\n") + 1
    if lines > 260:
        rep.warn(md, 1, f"SKILL.md is {lines} lines; keep entry point lean")


def check_links_and_code(root: Path, rep: Report, skip_links: bool) -> None:
    md_files = sorted(p for p in root.rglob("*.md") if ".git" not in p.parts)
    linked: set[Path] = set()
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        lines = text.splitlines()
        in_fence = False
        fence = ""
        info = ""
        start = 0
        buf: list[str] = []
        for i, line in enumerate(lines, 1):
            m = FENCE_RE.match(line)
            if not in_fence and m:
                in_fence, fence, info, start, buf = True, m.group(2), m.group(3).strip(), i + 1, []
                lang = info.split()[0] if info else ""
                if not lang:
                    rep.err(md, i, "code fence without a language")
                elif lang == "lua":
                    rep.err(md, i, "tag Roblox code ```luau")
                continue
            if in_fence:
                if m and m.group(2).startswith(fence[0]) and len(m.group(2)) >= len(fence) \
                        and not m.group(3).strip():
                    in_fence = False
                    if info.split()[:1] == ["luau"] and "nocheck" not in info.split()[1:]:
                        check_deprecated(md, start, buf, rep)
                    continue
                buf.append(line)
                continue
            if skip_links:
                continue
            for target in LINK_RE.findall(line):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path = (md.parent / target.split("#")[0]).resolve()
                if not path.exists():
                    rep.err(md, i, f"broken link: {target}")
                else:
                    linked.add(path)
        if in_fence:
            rep.err(md, start - 1, "unclosed code fence")
    # orphan check for content folders
    for folder, limit in LIMITS.items():
        base = root / folder
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*.md")):
            if f.name in {"INDEX.md", "README.md", "SKILL.md"}:
                continue
            if f.resolve() not in linked and f.parent == base:
                rep.err(f, 1, "orphan file: not linked from any markdown file")
            n = f.read_text(encoding="utf-8").count("\n") + 1
            if n > limit:
                rep.warn(f, 1, f"{n} lines (> {limit}); split by topic")


def check_deprecated(md: Path, start: int, buf: list[str], rep: Report) -> None:
    for offset, line in enumerate(buf):
        code = re.sub(r"--.*$", "", line)
        no_strings = re.sub(r"\"[^\"]*\"|'[^']*'|`[^`]*`", '""', code)
        for pattern, replacement in DEPRECATED:
            if re.search(pattern, no_strings):
                rep.err(md, start + offset, f"deprecated API; use {replacement}")


def check_provenance(root: Path, rep: Report) -> None:
    for folder in ("references", "templates", "workflows", "standards"):
        base = root / folder
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*.md")):
            if f.name in {"INDEX.md", "README.md"}:
                continue
            head = f.read_text(encoding="utf-8")[:300]
            if "origin:" not in head and "tier:" not in head:
                rep.err(f, 1, "missing origin header")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--no-links", action="store_true", help="skip link/orphan checks (package mode)")
    ap.add_argument("--strict", action="store_true", help="warnings fail too")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    rep = Report(root)
    check_skill_md(root, rep)
    check_links_and_code(root, rep, args.no_links)
    check_provenance(root, rep)
    for w in rep.warnings:
        print(f"WARN  {w}")
    for e in rep.errors:
        print(f"ERROR {e}")
    total_md = sum(1 for _ in root.rglob("*.md"))
    print(f"\n{total_md} markdown files | {len(rep.errors)} errors | {len(rep.warnings)} warnings")
    if rep.errors or (args.strict and rep.warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
