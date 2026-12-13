<!-- origin: legacy-lessons -->
# Tycoon: Launch

> Tycoon progression, monetization, performance, and launch checks.
> Verify against current docs before relying on details.

## Progression Design

### Cost Scaling

Use **exponential scaling** to pace progression. Each tier should feel meaningfully more expensive than the last, creating a satisfying sense of investment.

| Tier | Cost Range | Income Range (per drop/tick) | Time to Earn (approx) |
|---|---|---|---|
| tier 1 (Starter) | $100 - $500 | $5 - $10 | 0 - 10 minutes |
| Tier 2 (Mid-game) | $2,500 - $15,000 | $25 - $75 | 15 - 45 minutes |
| Tier 3 (Late-game) | $50,000 - $250,000 | $150 - $500 | 1 - 3 hours |
| Tier 4 (End-game) | $500,000 - $2,000,000 | $1,000 - $5,000 | 3 - 8 hours |

**Scaling formula:**

```text
cost(tier) = baseCost * (scaleFactor ^ (tier - 1))
```

Example with `baseCost = 100` and `scaleFactor = 5`:

```text
Tier 1: 100
Tier 2: 500
Tier 3: 2,500
Tier 4: 12,500
Tier 5: 62,500
```

### Unlock Order

Structure the unlock tree as a **linear chain with branches**:

```text
BasicDropper --> Conveyor --> SmallCollector
                                  |
                          AdvancedDropper --> LargeCollector --> CashRegister
                                                                     |
                                                              MegaDropper --> AutoCollector
                                                                     |
                                                              (Branch) Decoration items
```

**Design rules:**
- Every tier begins with a new dropper (the income source).
- Collectors are the currency conversion point -- no collector means dropper parts pile up.
- Passive income buildings provide income without dropper interaction.
- Decorations/cosmetics branch off the main line as optional purchases.

### Prestige / Rebirth System

When the player reaches a total earnings threshold, they can **prestige**:

1. All buildings are destroyed and currency resets to 0.
2. The player gains a permanent income multiplier (e.g., +25% per level).
3. New prestige-exclusive buildings or cosmetics may unlock.
4. A prestige counter/badge displays on their plot.

**Prestige balancing:**

| Prestige Level | Multiplier | Required Total Earnings |
|---|---|---|
| 1 | 1.25x | $500,000 |
| 2 | 1.50x | $1,500,000 |
| 3 | 1.75x | $5,000,000 |
| 5 | 2.25x | $25,000,000 |
| 10 | 3.50x | $500,000,000 |

Each prestige should feel faster than the previous one due to the multiplier, but the required earnings threshold grows faster to maintain challenge.

---

## Monetization Strategy

For complete implementation details, load `references/monetization/gamepasses-products.md`.

### GamePasses (One-Time, Permanent)

| GamePass | Price (Robux) | Effect |
|---|---|---|
| **Auto-Collect** | 249 | Dropper parts automatically convert to currency without reaching the collector |
| **2x Income** | 499 | All income (dropper + passive) is doubled |
| **VIP** | 149 | Exclusive plot decoration, name color, VIP badge |
| **Extra Plot Area** | 349 | Unlocks an additional build zone on the player's plot |

### Developer Products (Repeatable)

| Product | Price (Robux) | Effect |
|---|---|---|
| **$10,000 Cash** | 49 | Instant currency injection |
| **$100,000 Cash** | 249 | Larger currency injection |
| **Skip Tier** | 99 | Instantly unlocks the next building in the tree |
| **Instant Prestige** | 199 | Prestige without meeting the earnings requirement |

### Monetization Placement

- **Auto-Collect prompt** appears after the player manually collects 50 dropper parts (they understand the pain point).
- **2x Income prompt** appears contextually when the player cannot afford a building ("Need more cash? 2x Income makes everything faster.").
- **Cash products** are available in a shop GUI accessible at any time, never force-prompted.
- **Skip Tier** only appears in the upgrade tree UI next to locked buildings.

### Revenue Estimate

```text
Conservative (1,000 DAU, 2% conversion, avg $100 Robux purchase):
  Daily: 1,000 * 0.02 * 100 = 2,000 Robux
  Monthly: ~60,000 Robux (~$210 USD)

Moderate (10,000 DAU, 3% conversion, avg $150 Robux purchase):
  Daily: 10,000 * 0.03 * 150 = 45,000 Robux
  Monthly: ~1,350,000 Robux (~$4,725 USD)
```

---

## Performance Considerations

### The Dropper Part Problem

Tycoons generate **many small parts** from droppers. With 8 plots each running 3 droppers at 1-second intervals, that is 24 new parts per second entering the Workspace. Without management, this kills framerate -- especially on mobile.

### Mitigation Strategies

| Strategy | Implementation |
|---|---|
| **Per-plot part cap** | `TycoonConfig.Dropper.maxPartsPerPlot = 50`. Stop spawning when the cap is reached. |
| **Part lifetime** | `Debris:AddItem(part, 15)`. Parts auto-destroy after 15 seconds if uncollected. |
| **Instant collection** | Auto-Collect GamePass bypasses part spawning entirely -- just ticks currency. |
| **Batch collection** | Collector processes all touching parts per heartbeat instead of per-touch-event. |
| **Client-side VFX** | Dropper part visuals can be client-side (UnreliableRemoteEvent for spawn position), with only the collector hit being server-authoritative. |
| **StreamingEnabled** | Enable `Workspace.StreamingEnabled` so players only load nearby tycoons, not all 8. |
| **MeshPart optimization** | Use simple Part primitives for dropper parts, not MeshParts or Unions. |

### StreamingEnabled Configuration

```text
Workspace.StreamingEnabled = true
Workspace.StreamingMinRadius = 128    -- studs guaranteed loaded
Workspace.StreamingTargetRadius = 256 -- studs attempted
StreamingIntegrityMode = Enum.StreamingIntegrityMode.PauseOutsideLoadedArea
```

With plots spaced 100 studs apart, a player only loads their own plot and the two nearest neighbors, not all 8.

### Memory Management Checklist

- [ ] Every `.Touched` connection is cleaned up when the plot is released
- [ ] Dropper loop threads are cancelled via `task.cancel()` on player leave
- [ ] Passive income threads are cancelled on player leave
- [ ] `playerPartCount` is decremented when parts are destroyed (use `Destroying` event)
- [ ] `playerBuildings`, `playerCurrency`, `playerMultipliers` tables are nil-ed on leave
- [ ] Cloned building models are destroyed when the plot is released

---

## Launch Checklist

### Tycoon-Specific Items

- [ ] **Plot count matches max players.** If `Players.MaxPlayers = 8`, provide at least 8 plots. Warn or queue players if all plots are taken.
- [ ] **Cost curve tested end-to-end.** Play through the entire progression as a free player. Time each tier. Adjust costs if any tier takes more than 30 minutes without purchases.
- [ ] **Dropper parts clean up reliably.** Join, AFK for 10 minutes, confirm parts are not piling up indefinitely. Check `playerPartCount` stays under the cap.
- [ ] **Plot release works on disconnect.** Leave the game, rejoin, confirm the old plot is available and clean.
- [ ] **Data persistence implemented.** Currency and owned buildings save on leave and restore on rejoin. Use ProfileService or ProfileStore (see SE-1 in SKILL.md).
- [ ] **Prestige resets correctly.** All buildings removed, currency zeroed, multiplier applied, dropper/passive threads stopped and restarted.
- [ ] **GamePasses grant correctly.** Test Auto-Collect (parts skip physics), 2x Income (verify doubled amounts), VIP cosmetics.
- [ ] **Developer Products grant correctly.** Purchase cash packs, verify idempotent `ProcessReceipt`, check `PurchaseHistory` DataStore.
- [ ] **Mobile-friendly.** Test on a low-end device. Confirm steady 30+ FPS with all droppers running. Enable StreamingEnabled.
- [ ] **Button pads respond on all devices.** Touch, click, and gamepad all trigger pad purchases. Test the `.Touched` event fires reliably.
- [ ] **No currency exploits.** Disconnect the client from the internet mid-purchase. Rapidly touch pads. Fire fake RemoteEvents. Confirm the server rejects all invalid requests.
- [ ] **Leaderboard visible.** `leaderstats` displays correctly on the player list.
- [ ] **Plot ownership label visible.** BillboardGui shows owner name from a reasonable distance.
- [ ] **Sound effects present.** Purchase sound on pad activation, dropper spawn sound, collector collection sound, prestige fanfare.
- [ ] **Tutorial / first-time experience.** New players are guided to their first pad. Consider a brief arrow or highlight pointing to the first purchase.

### General Launch Items

Refer to `workflows/publish-checklist.md` for the full publish workflow including game icon, thumbnails, description, social links, and Roblox review submission.
