<!-- origin: legacy-lessons -->
# Battlegrounds: Launch

> Battlegrounds progression, monetization, performance, and launch checks.
> Verify against current docs before relying on details.

## Progression Design

Battle royale progression must never grant permanent power advantages. All combat is
skill-based with equal access to loot on the ground.

### XP and Leveling

| Action | XP Reward |
|---|---|
| Survive to top 50% | +50 XP |
| Survive to top 25% | +100 XP |
| Survive to top 10% | +200 XP |
| Victory Royale (1st) | +500 XP |
| Per elimination | +50 XP |
| Damage dealt (per 100) | +10 XP |
| Match completed | +25 XP |

### Cosmetic Unlocks

- **Level milestones** unlock free cosmetic items (skins, emotes, trails).
- **Seasonal ranks** (Bronze/Silver/Gold/Diamond/Champion) based on placement consistency.
- **Lifetime stats** tracked: total wins, total kills, K/D ratio, matches played.

### Battle Pass Integration

Each season (6-8 weeks) offers a battle pass with 100 tiers:
- **Free track:** ~25 free rewards spread across tiers (basic skins, sprays, small currency).
- **Premium track:** unlocked via Robux purchase, adds rewards at every tier.
- Progression is XP-based, not pay-to-skip (or offer limited tier-buy for late joiners).

---

## Monetization Strategy

**Core principle:** No pay-to-win. All purchasable items are cosmetic only.

### Revenue Streams

| Product | Pricing (Robux) | Type |
|---|---|---|
| Battle Pass (seasonal) | 499-799 | Seasonal content |
| Character Skins | 100-500 | Cosmetic |
| Weapon Skins | 50-250 | Cosmetic (visual only) |
| Emotes / Dances | 75-200 | Cosmetic |
| Glider / Parachute Skins | 100-300 | Cosmetic |
| Drop Trail Effects | 50-150 | Cosmetic |

### Gamepass Ideas

| Gamepass | Price | Benefit |
|---|---|---|
| VIP | 499 | 2x XP, exclusive lobby area, VIP badge |
| Stat Tracker | 199 | Detailed match stats, heatmaps, leaderboard access |
| Emote Pack | 299 | Bundle of 10 emotes |

### Anti-P2W Safeguards

- Weapon skins never modify stats (damage, fire rate, accuracy stay identical).
- No purchasable weapons, ammo, or armor.
- XP boosts are acceptable but must not gate gameplay content.
- Matchmaking never considers spend amount.

---

## Performance Considerations

### Many Players in One Server

- **Server tick budget:** Target 30Hz server heartbeat. Profile with `debug.profilebegin()`.
- **Player cap:** Start with 30-50 players. Stress test before going higher.
- **Character replication:** Use `StreamingEnabled = true` to only replicate nearby characters.
- **StreamingIntegrity:** Set to `Enum.StreamingIntegrity.Minimum` for BR maps.
- **StreamingTargetRadius:** 256-512 studs depending on map size.

### Weapon / Projectile Optimization

```luau
-- Use raycasts for hitscan weapons, NOT physical Part projectiles
local function fireHitscan(origin: Vector3, direction: Vector3, maxRange: number): RaycastResult?
    local params = RaycastParams.new()
    params.FilterType = Enum.RaycastFilterType.Exclude
    params.FilterDescendantsInstances = { player.Character }

    return workspace:Raycast(origin, direction.Unit * maxRange, params)
end
-- For visual bullet trails, use Beams or tweened Attachments (client-side only)
```

- **Hitscan weapons:** One `workspace:Raycast()` per shot. Cheap and accurate.
- **Projectile weapons (rockets, grenades):** Simulate trajectory with math on server,
  use client-side visual parts that get cleaned up.
- **Never create physical Part projectiles** for every bullet. This kills server performance.

### Map Optimization

- **Part count:** Keep under 10,000 unique parts. Use MeshParts over Unions.
- **Texture budget:** Reuse materials. Use Roblox PBR materials where possible.
- **LOD:** Place distant scenery as low-poly Decals or MeshParts with minimal collision.
- **Destroy loot items** immediately on pickup (do not just hide them).
- **Workspace cleanup:** Remove dead player ragdolls after 5 seconds.

### Distant Player Rendering

```luau
-- Reduce render fidelity for distant players on the client
RunService.Heartbeat:Connect(function()
    local myPos = localPlayer.Character and localPlayer.Character.PrimaryPart
    if not myPos then return end

    for _, otherPlayer in Players:GetPlayers() do
        if otherPlayer == localPlayer then continue end
        local otherChar = otherPlayer.Character
        if not otherChar then continue end

        local dist = (otherChar:GetPivot().Position - myPos.Position).Magnitude
        -- Beyond 200 studs: hide accessories, simplify rendering
        for _, accessory in otherChar:GetChildren() do
            if accessory:IsA("Accessory") then
                accessory:FindFirstChildWhichIsA("BasePart").LocalTransparencyModifier =
                    if dist > 200 then 1 else 0
            end
        end
    end
end)
```

### Network Optimization

- Batch zone updates: broadcast once per second, not every frame.
- Kill feed uses `FireAllClients` sparingly (only on elimination events).
- Loot pickups: use ProximityPrompt server validation, do not replicate all loot state every frame.

---

## Launch Checklist

### Zone / Storm Balance
- [ ] Zone timing tested with minimum player count (does final zone close before match drags)
- [ ] Zone timing tested with maximum player count (enough time to loot and rotate)
- [ ] Zone damage per phase escalates appropriately (early = warning, late = lethal)
- [ ] Zone center randomization stays within map bounds
- [ ] Zone visual indicator is clear on minimap at all phases

### Loot Distribution
- [ ] Every landing area has at least 2-3 loot spawn points
- [ ] Rarity distribution tested over 100+ matches (Legendary < 5% of drops)
- [ ] No "dead zones" where players land with zero loot access
- [ ] High-tier loot areas balanced by higher risk (more exposed, central)
- [ ] Weapon balance: no single weapon dominates all ranges

### Player Count
- [ ] Minimum player count starts a match correctly (tested with 4 players)
- [ ] Maximum player count does not cause server lag (profiled at 50 players)
- [ ] Server FPS stays above 25 at max player count
- [ ] Lobby handles players joining mid-countdown gracefully
- [ ] Players disconnecting mid-match do not break match state

### Spectator Mode
- [ ] Eliminated player camera transitions smoothly to spectator view
- [ ] Cycling between alive players works with Q/E keys
- [ ] Spectator cannot interact with game world (no input leaks)
- [ ] Spectator UI shows target player name, health, kill count
- [ ] Spectating ends and returns to lobby on match end

### Progression and Rewards
- [ ] XP awarded correctly based on placement and kills
- [ ] Battle pass tiers increment with XP
- [ ] Cosmetic items apply correctly in lobby and in-match
- [ ] Leaderboard updates after each match

### Security
- [ ] All damage calculations are server-authoritative
- [ ] Loot pickup validated server-side (proximity check, item exists, not already taken)
- [ ] Remote events rate-limited (especially weapon fire and movement)
- [ ] Kill credit cannot be spoofed via client
- [ ] Zone damage cannot be bypassed by client exploits
- [ ] Inventory manipulation impossible from client (server owns inventory state)

### Mobile and Performance
- [ ] Touch controls for drop, aiming, looting tested on mobile
- [ ] Frame rate acceptable on low-end devices with StreamingEnabled
- [ ] UI scales correctly on small screens
- [ ] Part count under budget at all match phases

### Pre-Launch Stress Test
- [ ] Run 10+ full matches with target player count
- [ ] Monitor server memory (should not climb across matches -- check for leaks)
- [ ] Verify cleanup phase removes all loot, resets all systems
- [ ] Test rapid back-to-back matches (no state bleed between rounds)
