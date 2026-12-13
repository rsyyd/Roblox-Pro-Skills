<!-- origin: legacy-lessons -->
# Obby: Launch

> Obby progression, monetization, performance, and launch checks.
> Verify against current docs before relying on details.

## Progression Design

### Difficulty Curve

Stages should follow a clear difficulty ramp. The first 10-20 stages serve as a tutorial, teaching one mechanic at a time.

| Stage Range | Difficulty | New Mechanics Introduced |
|---|---|---|
| 1-10 | Beginner | Basic jumps, simple gaps |
| 11-25 | Easy | Kill bricks (stationary), longer jumps |
| 26-50 | Medium | Moving platforms, disappearing platforms |
| 51-80 | Hard | Spinning obstacles, conveyors, combinations |
| 81-100 | Expert | Multi-mechanic gauntlets, precision timing |
| 100+ | Master / Bonus | Secret stages, extreme difficulty |

### Themed Worlds

Group stages into themed worlds to provide visual variety and a sense of progression:

- **Grasslands (1-20)** — Bright greens, simple geometry, welcoming atmosphere
- **Lava Caves (21-40)** — Red/orange palette, fire particles, kill bricks everywhere
- **Ice Kingdom (41-60)** — Slippery surfaces (reduced friction), blue/white tones
- **Sky Islands (61-80)** — Floating platforms, wind effects, high-altitude feel
- **Space Station (81-100)** — Low gravity zones, dark backdrop with stars, neon obstacles

### Bonus and Secret Stages

- Hidden paths that branch off main stages, rewarding exploration with exclusive badges
- "Challenge rooms" accessible via a lobby portal that rotate weekly
- Timed challenge stages that only appear during events

---

## Monetization Strategy

### DevProducts (Repeatable Purchases)

| Product | Price (Robux) | Description |
|---|---|---|
| Skip Stage | 25-75 | Instantly complete the current stage and move to the next |
| Extra Life Token | 10 | Respawn at exact death location instead of checkpoint (one use) |
| Speed Boost (5 min) | 50 | 1.5x WalkSpeed for 5 minutes |

### GamePasses (One-Time Purchases)

| GamePass | Price (Robux) | Description |
|---|---|---|
| Auto-Save Progress | 149-299 | Checkpoints automatically save between sessions (free players lose progress on leave) |
| 2x Speed | 199 | Permanent 1.3x WalkSpeed boost |
| Trail Effects | 99 | Unlocks a selection of trail effects behind the player |
| VIP Stages | 399 | Access to exclusive VIP-only bonus stages |
| Radio / Boombox | 149 | Play custom music while playing |

### Cosmetic Shop

- Trail effects (fire, rainbow, sparkle, etc.) sold individually as DevProducts
- Win effects (particle burst on stage completion)
- Character auras

### Revenue Optimization Tips

- Place the "Skip Stage" prompt on the death screen after 5+ deaths on the same stage
- Offer a "Stage Pack" bundle (skip 10 stages at a discount)
- Show a progress-save reminder when free players attempt to leave

---

## Performance Considerations

Obbys are inherently lightweight compared to combat or open-world games. The primary concerns are:

### Physics and Part Movement

- **Anchored parts only** for all obstacles. Never use unanchored parts for platforms.
- Use `TweenService` for moving platforms instead of setting CFrame every frame. Tweens are interpolated on the client and perform better.
- For spinning obstacles that must use `RunService.Heartbeat`, keep the part count low per stage. Only spin parts in stages that have active players nearby.

### Stage Streaming

- Use `Workspace.StreamingEnabled = true`. Obbys benefit greatly from streaming because players only need to load the stage they are currently on.
- Set `ModelStreamingMode` on each stage folder to `Opportunistic` for non-adjacent stages and `Persistent` for the current and next stage.

### Memory

- Avoid excessive decal/texture usage per stage — reuse materials across stages in the same world theme.
- Keep part counts under 200 per stage for optimal performance.
- Use `MeshPart` over `Union` operations where possible (unions have higher memory cost).

### Common Pitfalls

- Do not create new `Instance` objects (like BodyVelocity) on every Touched event without cleanup. Always check if one already exists or use a debounce.
- Avoid connecting `Touched` events to parts that fire extremely rapidly (like spinning kill bricks touching the baseplate). Use collision groups to prevent obstacle-to-obstacle touches.

---

## Launch Checklist

### Stage Verification

- [ ] Playtest every stage start-to-finish — confirm each one is completable
- [ ] Verify every checkpoint saves correctly (touch checkpoint, die, confirm respawn location)
- [ ] Test respawn behavior: death should teleport to last checkpoint within 1 second
- [ ] Confirm stage completion triggers correctly advance the player to the next stage
- [ ] Test the first-time player experience: joining with no save data should place the player at Stage 1

### Obstacle QA

- [ ] Kill bricks reliably trigger death on touch (no gaps in collision)
- [ ] Moving platforms move smoothly with no jitter or teleporting
- [ ] Disappearing platforms reappear correctly after their timer
- [ ] Spinning obstacles rotate at a consistent speed with no stuttering
- [ ] Conveyor belts apply velocity in the correct direction

### Progression and Data

- [ ] DataStore saves and loads correctly (test with multiple accounts)
- [ ] Stage skip DevProduct works and advances the player
- [ ] Leaderboard displays correct times and updates on new records
- [ ] Timer resets properly when starting a new stage

### Performance

- [ ] StreamingEnabled is on and configured per stage
- [ ] No memory leaks from Touched event connections (check for dangling connections)
- [ ] Test with 20+ players to verify server performance under load
- [ ] Confirm no physics glitches at stage boundaries

### Monetization

- [ ] All GamePasses grant their benefits immediately on purchase
- [ ] All DevProducts process correctly and deliver their effect
- [ ] Skip stage prompt appears at the right moment (after repeated deaths)
- [ ] VIP stages are inaccessible without the GamePass

### Polish

- [ ] Every stage has a visible checkpoint indicator (color change or particle effect on touch)
- [ ] Stage transition has a brief UI notification ("Stage 5 Complete!")
- [ ] Timer GUI is visible and updating in real time
- [ ] Background music and ambient sound are present
- [ ] Thumbnail and game icon are set and visually appealing
