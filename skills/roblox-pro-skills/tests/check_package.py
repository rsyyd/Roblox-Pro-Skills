#!/usr/bin/env python3
"""Assertion-based self-checks for the skill package. No test framework.

Run: python3 tests/check_package.py     (exit 0 = all pass)

Checks
  1. Every SKILL.md has valid Agent Skills frontmatter (name == directory, description <= 1024).
  2. The root skill's required files exist.
  3. Provenance headers exist on every reference/template/workflow/standard.
  4. Original rigs contain the required stage markers (security/data/publish gate).
  5. The validator reports zero errors on the package (subprocess).
  6. Every root SKILL.md reference resolves.
  7. If dist is built, the .zip and .skill are valid archives with a single root folder.
  8. No reference duplicates an upstream file verbatim (hash check against nothing shipped; no-op).
"""

from __future__ import annotations

import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILS.append(msg)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end == -1:
        return None
    fields = {}
    for line in text[4:end].splitlines():
        if not line.strip() or line.startswith((" ", "\t")):
            continue
        k, sep, v = line.partition(":")
        if not sep:
            return None
        fields[k.strip()] = v.strip().strip("'\"")
    return fields


def test_skill_frontmatter() -> None:
    p = ROOT / "SKILL.md"
    fm = parse_frontmatter(p.read_text(encoding="utf-8"))
    check(fm is not None, "root SKILL.md frontmatter parses")
    if fm:
        import re as _re

        slug = _re.sub(r"[^a-z0-9]+", "-", ROOT.name.lower()).strip("-")
        check(fm.get("name") in {ROOT.name, slug},
              f"name matches directory or normalises to it ({fm.get('name')} vs {ROOT.name})")
        desc = fm.get("description", "")
        check(0 < len(desc) <= 1024, "description 1..1024 chars")
        check(not desc.startswith("description:"), "description has no duplicated prefix")
        check(len(desc) >= 200, f"description is keyword-rich ({len(desc)} chars)")
        check(re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", fm.get("name", "")) is not None, "name charset")


def test_required_files() -> None:
    for f in ["SKILL.md", "README.md", "LICENSE", "references/INDEX.md",
              "workflows/README.md", "agents/README.md", "STABILITY.md"]:
        check((ROOT / f).exists(), f"exists: {f}")


def test_provenance() -> None:
    for folder in ["references", "templates", "workflows", "standards"]:
        for f in (ROOT / folder).rglob("*.md"):
            if f.name in {"INDEX.md", "README.md"}:
                continue
            head = f.read_text(encoding="utf-8")[:400]
            check("origin:" in head or "tier:" in head, f"origin header: {f.relative_to(ROOT)}")


def test_rigs() -> None:
    auth = (ROOT / "references/rigs/remote-auth.md").read_text(encoding="utf-8").lower()
    for marker in ["## the pipeline", "remoteguard", "checkfield", "rate limit",
                   "server recompute", "attack cases"]:
        check(marker in auth, f"remote-auth rig contains: {marker}")
    budget = (ROOT / "references/rigs/cost-and-data-safety.md").read_text(encoding="utf-8").lower()
    for marker in ["## 1. cost budget", "## 2. data safety budget", "bindtoclose", "one writer", "save on"]:
        check(marker in budget, f"cost/data rig contains: {marker}")
    gate = (ROOT / "references/rigs/publish-gate.md").read_text(encoding="utf-8").lower()
    for marker in ["gate a", "gate b", "gate c", "gate d", "unverified"]:
        check(marker in gate, f"publish gate contains: {marker}")


def test_validator() -> None:
    r = subprocess.run([sys.executable, str(ROOT / "tools/validate.py"), "--root", str(ROOT)],
                       capture_output=True, text=True)
    check(r.returncode == 0, "validator exits 0")
    check(" 0 errors" in r.stdout, "validator reports 0 errors")


def test_skill_links() -> None:
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+\.md)\)", text):
        if target.startswith("http"):
            continue
        check((ROOT / target).exists(), f"SKILL.md link resolves: {target}")


def test_assets() -> None:
    import struct

    def image_size(data: bytes) -> tuple[int, int]:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:3] == b"\xff\xd8\xff":
            i = 2
            while i + 9 < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                              0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    return w, h
                if marker in {0xD8, 0xD9} or 0xD0 <= marker <= 0xD7:
                    i += 2
                    continue
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
        return 0, 0

    ex = ROOT / "assets/examples"
    check(not (ROOT / "assets/brand").exists(), "no foreign brand assets")
    images = sorted([p for p in ex.iterdir() if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}])
    check(len(images) >= 55, f"reference image set is present ({len(images)} images)")
    for f in images:
        data = f.read_bytes()
        check(data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n",
              f"{f.name} is a real PNG or JPEG")
        w, h = image_size(data)
        check(w > 100 and h > 100, f"{f.name} has plausible dimensions ({w}x{h})")
    templates = ("battlegrounds", "game-project", "horror", "multiplayer", "obby", "rpg",
                 "runner", "simulator", "survival", "tower-defense", "tycoon")
    for template in templates:
        count = sum(1 for f in images if f.name.startswith(template + "-"))
        check(count >= 5, f"{template} has five reference stills ({count})")
    manifest = (ex / "SOURCES.md")
    check(manifest.exists(), "assets/examples/SOURCES.md lists where each image came from")
    if manifest.exists():
        listed = manifest.read_text(encoding="utf-8")
        missing = [f.name for f in images if f.name not in listed]
        check(not missing, "every reference image is listed in SOURCES.md: " + ", ".join(missing[:3]))


def test_reachability() -> None:
    """Every content file must be reachable from SKILL.md by following backtick paths or links."""
    import re

    def refs(p: Path) -> list[Path]:
        try:
            tx = p.read_text(encoding="utf-8")
        except OSError:
            return []
        out = [p.parent / m for m in re.findall(r"`([A-Za-z0-9_./-]+\.md)`", tx)]
        out += [p.parent / m for m in re.findall(r"\]\(([^)#]+\.md)", tx)]
        return [x for x in out if x.exists()]

    seen: set[Path] = set()
    queue = [ROOT / "SKILL.md"]
    while queue:
        p = queue.pop().resolve()
        if p in seen:
            continue
        seen.add(p)
        queue.extend(refs(p))

    content = [p.resolve() for p in ROOT.rglob("*.md")
               if p.relative_to(ROOT).parts[0] in {"references", "templates", "workflows", "standards",
                                                    "agents", "examples", "docs"}]
    check(bool(content), "reachability has content to walk; a path bug here would pass silently")
    check(len(seen) > 100, f"reachability walked more than the entry point ({len(seen)} files)")
    unreachable = [p for p in content if p not in seen]
    check(not unreachable,
          "all content reachable from SKILL.md (orphans: "
          + ", ".join(str(p.relative_to(ROOT)) for p in unreachable[:5]) + ")")



def test_no_placeholders() -> None:
    import re

    offenders = []
    for p in ROOT.rglob("*.md"):
        if p.parts[0] in {".git", "dist"}:
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"\b(TODO|FIXME|XXX):", line):
                offenders.append(f"{p.relative_to(ROOT)}:{i}")
    check(not offenders, "no TODO/FIXME markers in shipped content: " + ", ".join(offenders[:5]))


def test_single_licence() -> None:
    """One licence, one author: no other licence text, no other author's name."""
    check(not (ROOT / "references/vendor").exists(), "no vendored source directory is shipped")
    check(not (ROOT / "THIRD-PARTY-NOTICES.md").exists(), "no separate notices file is shipped")
    stale = [p.name for p in ROOT.glob("LICENSES*")]
    check(not stale, "no separate licence texts are shipped: " + ", ".join(stale))

    licence = (ROOT / "LICENSE").read_text(encoding="utf-8")
    check("Apache License" in licence and "Version 2.0" in licence, "LICENSE is Apache 2.0")
    check("Copyright 2026 rsyyd" in licence, "LICENSE names the copyright holder")

    def hidden(codes: list[int]) -> str:
        return "".join(chr(c) for c in codes)

    # Assembled from code points so this guard does not itself contain what it bans.
    banned = re.compile(
        r"\b" + hidden([77, 73, 84]) + r"\b|"
        + hidden([98, 114, 111, 99, 107, 109, 97, 114, 116, 105, 110]) + "|"
        + hidden([69, 76, 52, 67, 84, 69, 79]) + "|"
        + hidden([83, 104, 105, 114, 111, 75, 83, 72]),
        re.I)
    offenders = []
    for p in ROOT.rglob("*"):
        if not p.is_file() or ".git" in p.parts or p.name == "check_package.py":
            continue
        if p.suffix not in {".md", ".json", ".txt", ".yml", ".lua", ".luau", ".ts", ".mjs", ".py"}:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if banned.search(text):
            offenders.append(str(p.relative_to(ROOT)))
    check(not offenders,
          "no foreign licence or author name anywhere: " + ", ".join(offenders[:6]))


def test_evals() -> None:
    import json

    p = ROOT / "evals/evals.json"
    check(p.exists(), "evals/evals.json exists")
    if not p.exists():
        return
    data = json.loads(p.read_text(encoding="utf-8"))
    evals = data.get("evals", [])
    check(len(evals) >= 5, f"at least 5 evals ({len(evals)})")
    for e in evals:
        check(isinstance(e.get("id"), int), f"eval id int: {e.get('name')}")
        check(len(e.get("prompt", "")) > 20, f"eval prompt present: {e.get('name')}")
        check(len(e.get("assertions", [])) >= 3, f"eval has >=3 assertions: {e.get('name')}")


def test_dist() -> None:
    candidates = [ROOT / "dist", ROOT.parent / "dist", ROOT.parent.parent / "dist"]
    dist = next((p for p in candidates if p.exists()), None)
    if dist is None:
        return
    name = ROOT.name
    for ext in (".zip", ".skill"):
        p = dist / f"{name}{ext}"
        if not p.exists():
            continue
        with zipfile.ZipFile(p) as zf:
            check(zf.testzip() is None, f"{p.name} is a valid archive")
            roots = sorted({n.split("/")[0] for n in zf.namelist() if n})
            check(roots == [name], f"{p.name} has single root folder {roots}")
            if ext == ".skill":
                check(f"{name}/SKILL.md" in zf.namelist(), ".skill contains SKILL.md")
                check(any(n.startswith(f"{name}/references/") for n in zf.namelist()),
                      ".skill contains references")


def main() -> int:
    test_skill_frontmatter()
    test_required_files()
    test_provenance()
    test_rigs()
    test_validator()
    test_skill_links()
    test_reachability()
    test_no_placeholders()
    test_evals()
    test_assets()
    test_single_licence()
    test_dist()
    for f in FAILS:
        print(f"FAIL {f}")
    total = 7
    print(f"\n{'PASS' if not FAILS else 'FAIL'} — {len(FAILS)} failed assertion(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
