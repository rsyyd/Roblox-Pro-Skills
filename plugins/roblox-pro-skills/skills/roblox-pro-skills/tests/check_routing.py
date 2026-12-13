#!/usr/bin/env python3
"""Routing test: every realistic prompt must resolve to existing files.

The route table below mirrors `agents/skill-router.md`; the check is mechanical so a renamed or
deleted reference breaks the build instead of silently rotting the router.

Run: python3 tests/check_routing.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ROUTES: dict[str, list[str]] = {
    "build tycoon": ["workflows/build-from-brief.md", "templates/tycoon/overview.md"],
    "combat remote damage": ["references/rigs/remote-auth.md",
                             "references/gameplay/combat-architecture.md",
                             "references/security/server-authoritative-design.md"],
    "data lost on shutdown": ["references/rigs/cost-and-data-safety.md",
                              "references/data/profileservice.md",
                              "references/troubleshooting/sharp-edges-critical.md"],
    "shop ui mobile": ["standards/ui-ux-standards.md", "references/ui/layout.md",
                       "references/ui/input.md"],
    "map feels empty": ["workflows/build-map.md", "standards/ui-ux-standards.md",
                        "references/world/current-api.md"],
    "fps drops": ["workflows/optimize-project.md", "references/performance/guide.md",
                  "references/performance/profiling.md"],
    "rojo ci": ["references/tooling/rojo-wally.md", "references/tooling/git-cicd.md",
                "references/tooling/ci-workflow.md"],
    "connect studio": ["workflows/integrate-mcp.md", "references/studio/official-mcp.md",
                       "references/studio/bridge-setup.md"],
    "edit via rustudio": ["workflows/integrate-rustudio.md", "references/studio/rustudio.md"],
    "deprecated animation api": ["references/luau/deprecated-apis.md",
                                 "references/luau/current-api.md",
                                 "references/animation/current-api.md"],
    "gamepass duplicate grant": ["references/monetization/gamepasses-products.md",
                                 "references/rigs/cost-and-data-safety.md",
                                 "references/security/current-api.md"],
    "npc lag": ["references/npc-ai/scaling.md", "references/npc-ai/current-api.md",
                "references/performance/guide.md"],
    "trading exploit": ["references/gameplay/trading-shop.md", "references/rigs/remote-auth.md",
                        "references/security/exploit-vectors.md"],
    "lobby rounds": ["references/networking/lobby-rounds.md",
                     "references/gameplay/systems-rounds.md"],
    "review script": ["workflows/audit-project.md", "workflows/code-review.md",
                      "references/code-review/current-api.md"],
    "ship game": ["references/rigs/publish-gate.md", "workflows/ship-game.md"],
    "write tests": ["workflows/test-project.md", "references/testing/frameworks.md",
                    "references/testing/mocking-integration.md"],
    "economy ethics": ["agents/game-designer.md", "references/monetization/pricing-ethics.md",
                       "references/design/core-loops.md"],
    "streaming broke map": ["references/architecture/streaming.md", "workflows/build-map.md"],
    "vehicle physics": ["references/physics/recipes.md", "references/physics/server-authority.md"],
    "ordered datastore": ["references/data/ordered-and-cross-server.md",
                          "references/data/current-api.md"],
    "open cloud webhook": ["references/open-cloud/webhooks.md",
                           "references/open-cloud/current-api.md"],
    "chat commands": ["references/chat/recipes.md", "references/chat/current-api.md"],
    "analytics retention": ["references/analytics/current-api.md",
                            "references/design/core-loops.md"],
    "ui accessibility": ["standards/ui-ux-standards.md", "references/ui/current-api.md",
                         "workflows/code-review.md"],
    "ui icons": ["standards/ui-ux-standards.md", "references/ui/foundations.md",
                 "references/studio/rustudio.md"],
    "make me a roblox game": ["workflows/kit-intake.md", "references/design/intake-interview.md",
                              "templates/game-project/GAME_BRIEF.md"],
    "scaffold project": ["templates/starter-kit/README.md", "workflows/kit-intake.md",
                         "references/architecture/service-layer.md"],
    "hud and tutorial": ["references/ui/hud-and-tutorial.md", "standards/ui-ux-standards.md"],
    "game feel": ["references/gameplay/game-feel.md", "references/ui/input.md",
                  "references/rigs/remote-auth.md"],
    "balance economy": ["references/monetization/economy-balance.md",
                        "references/design/core-loops.md"],
    "leaderboard and events": ["references/networking/social-and-events.md",
                               "references/data/ordered-and-cross-server.md"],
    "store page": ["references/monetization/publishing-store.md", "references/rigs/publish-gate.md"],
    "import models": ["references/world/art-and-audio-pipeline.md",
                      "references/reference-games/README.md"],
    "owner review round": ["references/design/review-loop.md", "templates/game-project/REVIEW_NOTES.md"],
    "studio session": ["references/studio/owner-session.md", "references/studio/mcp-orchestration.md"],
    "pick a niche": ["references/design/market-fit.md", "references/design/market-remeasure.md",
                     "tools/market_probe.py"],
    "phase prompt": ["references/design/prompt-library.md", "workflows/kit-intake.md",
                     "references/design/review-loop.md"],
    "egg hatch pet vfx": ["references/animation/effects-library.md",
                          "references/animation/particles-beams.md",
                          "references/audio/current-api.md"],
    "admin event effect": ["references/animation/effects-library.md",
                           "references/rigs/remote-auth.md"],
}


def main() -> int:
    fails = []
    for prompt, files in ROUTES.items():
        for f in files:
            if not (ROOT / f).is_file():
                fails.append(f"{prompt!r} -> missing {f}")
    for f in fails:
        print(f"FAIL {f}")
    print(f"{len(ROUTES)} routes, {sum(len(v) for v in ROUTES.values())} targets, "
          f"{len(fails)} failures")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
