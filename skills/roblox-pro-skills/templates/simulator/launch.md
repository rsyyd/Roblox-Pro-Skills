<!-- origin: legacy-lessons -->
# Simulator: Launch

> Simulator progression, monetization, performance, and launch checks.
> Verify against current docs before relying on details.

## Contents

- [Progression Design](#progression-design)
  - [Currency Curves](#currency-curves)
  - [Zone Unlock Costs](#zone-unlock-costs)
  - [Rebirth Multiplier Formula](#rebirth-multiplier-formula)
  - [Pet Rarity Drop Rates](#pet-rarity-drop-rates)
  - [Pet Leveling XP Curve](#pet-leveling-xp-curve)
- [Monetization Strategy](#monetization-strategy)
  - [GamePasses (One-Time Purchases)](#gamepasses-one-time-purchases)
  - [Developer Products (Repeatable Purchases)](#developer-products-repeatable-purchases)
  - [Placement Strategy](#placement-strategy)
  - [Ethical Guidelines](#ethical-guidelines)
- [Performance Considerations](#performance-considerations)
  - [Pet Rendering (Many Pets On Screen)](#pet-rendering-many-pets-on-screen)
  - [Zone Streaming](#zone-streaming)
  - [Particle Effect Budget](#particle-effect-budget)
  - [General Performance Rules for Simulators](#general-performance-rules-for-simulators)
- [Launch Checklist](#launch-checklist)
  - [First 10 Minutes](#first-10-minutes)
  - [Rebirth Flow](#rebirth-flow)
  - [Pet System](#pet-system)
  - [Zone Progression](#zone-progression)
  - [Monetization](#monetization)
  - [Data Persistence](#data-persistence)
  - [Performance](#performance)

---

## Progression Design

### Currency Curves

Use exponential scaling so early upgrades feel cheap and late upgrades feel aspirational.

```text
Upgrade Cost Formula:
  cost(level) = baseCost * costMultiplier ^ level

Examples (ClickPower, baseCost=50, multiplier=1.35):
  Level 0 -> 1:   50 coins
  Level 5 -> 6:   222 coins
  Level 10 -> 11: 985 coins
  Level 20 -> 21: 19,385 coins
  Level 50 -> 51: 14,830,476 coins
```

### Zone Unlock Costs

Zones should take progressively longer to unlock. The player should feel the stretch but never feel stuck for more than 10-15 minutes of active play.

| Zone | Unlock Cost | Approx. Time to Unlock |
|---|---|---|
| Zone 1 (Grasslands) | Free | Instant |
| Zone 2 (Desert) | 10,000 | 5-8 minutes |
| Zone 3 (Arctic) | 100,000 | 15-25 minutes |
| Zone 4 (Volcano) | 1,000,000 | 45-90 minutes |
| Zone 5 (Space) | 10,000,000 | 3-6 hours |

Each zone multiplies resource yield by 5x so progress rate increases with the player.

### Rebirth Multiplier Formula

```text
Multiplier = 1 + 0.1 * rebirths

Examples:
  0 rebirths: 1.0x (no bonus)
  1 rebirth:  1.1x
  5 rebirths: 1.5x
  10 rebirths: 2.0x
  25 rebirths: 3.5x
  50 rebirths: 6.0x

Rebirth Requirement:
  requirement(n) = 10,000 * 2.5^n

  Rebirth 1: 10,000 total coins earned
  Rebirth 2: 25,000
  Rebirth 5: 976,563
  Rebirth 10: 95,367,432
```

### Pet Rarity Drop Rates

Base rates (before luck modifiers):

| Rarity | Weight | Effective % |
|---|---|---|
| Common | 60 | 60% |
| Uncommon | 25 | 25% |
| Rare | 10 | 10% |
| Epic | 4 | 4% |
| Legendary | 1 | 1% |

**Luck modifier:** Each Luck upgrade level adds 5% to non-Common weights. The Lucky Egg GamePass doubles non-Common weights. After modifiers, weights are re-normalized.

```text
Example with Luck level 5 + Lucky Egg:
  Common:    60       (unchanged)
  Uncommon:  25 * 1.25 * 2 = 62.5
  Rare:      10 * 1.25 * 2 = 25
  Epic:       4 * 1.25 * 2 = 10
  Legendary:  1 * 1.25 * 2 = 2.5

  After normalization (total = 160):
  Common:    37.5%
  Uncommon:  39.1%
  Rare:      15.6%
  Epic:       6.3%
  Legendary:  1.6%
```

### Pet Leveling XP Curve

```text
XP required for level N:
  xp(level) = baseXP * level ^ 1.5

  Level 1 -> 2:   50 XP
  Level 5 -> 6:   559 XP
  Level 10 -> 11: 1,581 XP
  Level 20 -> 21: 4,472 XP
  Level 25 (max): cap
```

---

## Monetization Strategy

Simulators monetize through a mix of permanent GamePasses and consumable Developer Products. The goal is to make free players feel progression while giving paying players a satisfying speed boost.

### GamePasses (One-Time Purchases)

| GamePass | Robux | What It Does |
|---|---|---|
| **2x Coins** | 249 | Doubles all coin collection permanently |
| **Lucky Egg** | 199 | 2x luck for rare pet hatches |
| **Auto Collect** | 499 | Automatically collects nearby resources every few seconds |
| **VIP Zone** | 399 | Access to an exclusive zone with unique pets and 10x resources |
| **Extra Pet Slots** | 149 | +3 equipped pet slots (from 3 to 6) |
| **Triple Hatch** | 299 | Hatch 3 pets per egg instead of 1 |

### Developer Products (Repeatable Purchases)

| Product | Robux | What It Does |
|---|---|---|
| **1,000 Coins** | 49 | Instant currency |
| **10,000 Coins** | 199 | Best value currency pack |
| **100,000 Coins** | 799 | Whale currency pack |
| **Auto-Hatch (10 min)** | 25 | Temporarily auto-hatches eggs |
| **Instant Rebirth** | 99 | Skips rebirth requirement once |

### Placement Strategy

- **First 2 minutes:** No purchase prompts. Let the player experience the core loop.
- **After Zone 1 egg hatch:** Show Lucky Egg GamePass upsell (contextual, the player just hatched their first pet).
- **At Zone 2 gate:** "Unlock faster with 2x Coins!" soft prompt if the player lingers.
- **After first rebirth:** Auto Collect GamePass prompt (the player now understands the grind).
- **Shop GUI:** Always available via HUD button. Never force open.

### Ethical Guidelines

- Display exact pet rarity percentages on every egg.
- Free players can reach all non-VIP zones.
- No pay-to-win: GamePasses speed up progression, not gate it.
- Respect declined prompts: 60-second cooldown before re-prompting.

---

## Performance Considerations

### Pet Rendering (Many Pets On Screen)

In a populated server, dozens of players may each have 3-6 pets equipped. Rendering full 3D pet models for every player kills frame rate on mobile.

**Solution: LOD (Level of Detail) pet rendering**

```luau
-- Client-side pet display with distance-based LOD
local function updatePetDisplay(petModel: Model, distanceToCamera: number)
    if distanceToCamera < 50 then
        -- Full model: mesh, animations, particles
        petModel:SetAttribute("LOD", "Full")
        for _, part in petModel:GetDescendants() do
            if part:IsA("BasePart") then
                part.Transparency = 0
            end
        end
    elseif distanceToCamera < 150 then
        -- Billboard only: replace 3D model with a flat image
        petModel:SetAttribute("LOD", "Billboard")
        for _, part in petModel:GetDescendants() do
            if part:IsA("BasePart") and part.Name ~= "Root" then
                part.Transparency = 1
            end
        end
        -- Show BillboardGui with pet icon instead
    else
        -- Hidden: too far to matter
        petModel:SetAttribute("LOD", "Hidden")
        for _, part in petModel:GetDescendants() do
            if part:IsA("BasePart") then
                part.Transparency = 1
            end
        end
    end
end
```

**Rules of thumb:**
- Only render full pet models for the local player's pets and nearby players (within 50 studs).
- Use `BillboardGui` with a 2D icon for pets 50-150 studs away.
- Hide pets beyond 150 studs entirely.
- Limit particle effects to 1 emitter per pet maximum on mobile.

### Zone Streaming

Enable `StreamingEnabled` in Workspace properties. This is critical for simulators with large zone maps.

```text
Workspace.StreamingEnabled = true
Workspace.StreamingMinRadius = 128    -- minimum loaded area
Workspace.StreamingTargetRadius = 256 -- ideal loaded area
Workspace.StreamingPauseMode = Default
```

**Zone design rules:**
- Each zone should be a separate `Model` or `Folder` in Workspace. Roblox streams them in and out based on player proximity.
- Place zone gates at the boundary so streaming has time to load the next zone before the player arrives.
- Do not use `StreamingEnabled = false` just because things "pop in." Instead, add loading zones or transition tunnels between areas.

### Particle Effect Budget

| Device Tier | Max Particles Per Zone | Max Emitters Visible |
|---|---|---|
| Mobile / Low-end | 200 | 5 |
| Console / Mid-range | 500 | 15 |
| Desktop / High-end | 1000 | 30 |

Detect device tier with a simple heuristic:

```luau
local function getDeviceTier(): string
    local platform = UserInputService.TouchEnabled
    if platform then
        return "Low"
    end

    local quality = settings().Rendering.QualityLevel
    if quality == Enum.QualityLevel.Automatic then
        return "Mid"
    elseif quality.Value <= 4 then
        return "Low"
    elseif quality.Value <= 7 then
        return "Mid"
    else
        return "High"
    end
end
```

### General Performance Rules for Simulators

- Keep total part count under 10,000 in any loaded area. Use MeshParts over Unions.
- Resource nodes should be simple single-part objects with a `ClickDetector` or Attribute tag, not complex models.
- Debounce collection requests (0.2s server-side cooldown). Do not let rapid-fire clicks flood the server.
- Clean up player data from memory tables on `PlayerRemoving` to prevent memory leaks.
- Use `Workspace.SignalBehavior = Enum.SignalBehavior.Deferred` for better performance with many connections.

---

## Launch Checklist

Simulator-specific items to verify before publishing. Check these in addition to the general launch checklist from `workflows/publish-checklist.md`.

### First 10 Minutes

- [ ] Player collects their first resource within 5 seconds of spawning.
- [ ] First upgrade is purchasable within 30 seconds of play.
- [ ] First egg hatch happens within 2 minutes.
- [ ] Zone 2 gate is visible from spawn (creates aspirational goal).
- [ ] Currency counter and upgrade shop are immediately obvious in the HUD.
- [ ] A tooltip or tutorial guides the player to click their first resource node.

### Rebirth Flow

- [ ] Rebirth button appears only when the requirement is met (not before).
- [ ] Confirmation dialog warns the player what resets and what persists.
- [ ] After rebirth, the player feels noticeably faster (multiplier is tangible).
- [ ] Rebirth counter is visible on the HUD and leaderboard.
- [ ] Pets survive rebirth. Zone unlocks reset. Upgrades reset. Coins reset.

### Pet System

- [ ] Rarity percentages are displayed on every egg tooltip.
- [ ] Legendary drop at 1% means roughly 1 in 100 hatches. Test with 1,000 hatches and verify distribution.
- [ ] Pet equip/unequip is responsive (under 200ms round trip).
- [ ] Pet storage full state is handled gracefully with a clear message.
- [ ] Duplicate pets are allowed (players collect many of the same pet).

### Zone Progression

- [ ] Zone unlock costs are achievable without purchase. Test on a fresh account with no GamePasses.
- [ ] Each zone visually distinct (different biome, colors, skybox, music).
- [ ] Zone gate prevents entry without unlock (server validates, not just client).
- [ ] Resource nodes in later zones give proportionally more currency.

### Monetization

- [ ] All GamePasses grant correctly on purchase (test mid-session purchase).
- [ ] All DevProducts process correctly with idempotency (test double-receipt scenario).
- [ ] 2x Coins stacks multiplicatively with other multipliers.
- [ ] No purchase prompts in the first 2 minutes of play.
- [ ] Shop displays accurate prices and descriptions.

### Data Persistence

- [ ] Player data saves on leave, at intervals, and on server shutdown.
- [ ] Data loads correctly on rejoin (coins, pets, upgrades, zone unlocks, rebirths all preserved).
- [ ] Session locking prevents data duplication across servers (use ProfileService/ProfileStore).
- [ ] Data migration strategy exists for future schema changes.

### Performance

- [ ] Mobile frame rate stays above 30 FPS with 20 players in the same zone.
- [ ] Pet LOD system activates correctly at distance thresholds.
- [ ] StreamingEnabled is on. Zones load/unload without visible pop-in during normal play.
- [ ] Memory usage stays stable over 30+ minutes of play (no leaks from pet spawning/despawning).
