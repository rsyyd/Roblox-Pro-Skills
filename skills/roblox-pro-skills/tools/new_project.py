#!/usr/bin/env python3
"""Create a Roblox game project from the skill's starter kit.

    python3 tools/new_project.py <target-folder> <game-slug> [--brief docs/GAME_BRIEF.md]

  * copies templates/starter-kit/ to <target-folder> (must not exist or be empty)
  * replaces __GAME_SLUG__ with the slug in every text file
  * copies GAME_BRIEF.md, REVIEW_NOTES.md, AGENT_RULES.md and PLACEHOLDERS.md into <target>/docs/
    (the brief you pass replaces the blank template)

Then, in the new folder:  rokit install --no-trust-check  ->  bash tools/check_all.sh
which must print ALL CHECKS PASSED. Standard library only.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STARTER = ROOT / "templates" / "starter-kit"
TEMPLATES = ROOT / "templates" / "game-project"
TEXT_SUFFIXES = {".json", ".luau", ".md", ".toml", ".sh", ".gitignore"}
DOCS = ("GAME_BRIEF.md", "REVIEW_NOTES.md", "AGENT_RULES.md", "PLACEHOLDERS.md")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("slug", help="short project name: letters, digits, dashes, e.g. penguin-launch")
    ap.add_argument("--brief", help="a written GAME_BRIEF.md to copy instead of the blank template")
    args = ap.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{1,40}", args.slug):
        print("slug must be 2-41 letters, digits, dashes or underscores", file=sys.stderr)
        return 2
    if not STARTER.is_dir():
        print(f"starter kit missing: {STARTER}", file=sys.stderr)
        return 2

    target = Path(args.target).resolve()
    if target.exists() and any(target.iterdir()):
        print(f"{target} is not empty; pick a new folder", file=sys.stderr)
        return 2
    target.mkdir(parents=True, exist_ok=True)
    shutil.copytree(STARTER, target, dirs_exist_ok=True)

    for path in target.rglob("*"):
        if path.is_file() and (path.suffix in TEXT_SUFFIXES or path.name == ".gitignore"):
            text = path.read_text(encoding="utf-8")
            if "__GAME_SLUG__" in text:
                path.write_text(text.replace("__GAME_SLUG__", args.slug), encoding="utf-8", newline="")

    docs = target / "docs"
    docs.mkdir(exist_ok=True)
    for name in DOCS:
        source = TEMPLATES / name
        if name == "GAME_BRIEF.md" and args.brief:
            source = Path(args.brief)
        if source.exists():
            shutil.copy2(source, docs / name)
        else:
            print(f"warn: no {name} template at {source}", file=sys.stderr)

    print(f"Created {target}")
    print("Next: cd into it, run `rokit install --no-trust-check`, then `bash tools/check_all.sh`.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
