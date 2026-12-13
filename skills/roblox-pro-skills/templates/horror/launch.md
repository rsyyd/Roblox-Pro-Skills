<!-- origin: legacy-lessons -->
# Horror: Launch

> Horror progression, monetization, performance, and launch checks.
> Verify against current docs before relying on details.

## Progression Design

### Room/Level Structure

```text
Level 1: "The Arrival"
  - Tutorial area, teach flashlight, crouch, interact
  - Single monster encounter (scripted, not AI-driven)
  - 1 key, 1 locked door
  - Bright-ish ambient, long fog distance

Level 2: "The Basement"
  - Tighter corridors, reduced visibility
  - AI monster begins patrol (slow speed, small patrol area)
  - 2 keys, puzzle to reveal one key
  - Battery pickups become necessary

Level 3: "The Ward"
  - Multiple rooms, multiple patrol routes
  - Faster monster, wider detection radius
  - Hiding spots introduced
  - Narrative journals reveal backstory

Level 4: "The Core"
  - Near-total darkness, very short fog distance
  - Multiple monsters with different behaviors
  - Minimal battery pickups
  - Chase sequences with scripted route collapses

Level 5: "Escape"
  - Boss encounter or extended chase
  - Timed escape sequence
  - Ending branches based on collected items/choices
```

### Difficulty Scaling

| Factor | Early Levels | Mid Levels | Late Levels |
|---|---|---|---|
| Ambient Light | 0.8 - 1.2 | 0.3 - 0.6 | 0.02 - 0.1 |
| Fog Distance | 300 - 500 | 120 - 250 | 40 - 80 |
| Monster Speed | 8 - 10 | 14 - 18 | 20 - 24 |
| Sight Range | 30 - 40 | 50 - 60 | 70 - 90 |
| Battery Drain | 1/sec | 2/sec | 3/sec |
| Battery Pickups | Abundant | Moderate | Scarce |
| Hiding Spots | Many | Some | Few |

### Narrative Delivery

- **Journals/Notes:** Collectible TextLabels on SurfaceGuis attached to paper models. Each reveals a fragment of the story.
- **Environmental storytelling:** Bloodstains, overturned furniture, barricaded doors, scratches on walls.
- **Audio logs:** Short voice clips triggered by proximity to key objects.
- **Multiple endings:** Track player choices (who they save, what items they collect, whether they read all journals). Fire different ending cutscenes based on accumulated flags.

---

## Monetization Strategy

### DevProducts (Repeatable Purchases)

| Product | Price (Robux) | Description |
|---|---|---|
| Extra Life | 25 | Revive on the spot instead of restarting the level |
| Battery Pack | 10 | Instantly refill flashlight battery to 100% |
| Monster Repellent | 50 | Monsters ignore you for 30 seconds |

### GamePasses (One-Time Purchases)

| GamePass | Price (Robux) | Description |
|---|---|---|
| Bonus Chapter | 149 | Unlock an additional story chapter after the main game |
| Upgraded Flashlight | 99 | Brighter beam, slower battery drain (1.5x range, 0.6x drain) |
| Night Vision Mode | 199 | Toggle-able green-tinted vision boost (slight ambient increase) |
| All Skins Pack | 129 | Exclusive character skins (glowing eyes, tattered outfit, etc.) |
| Skip Level | 49 | Skip to the next level if stuck |

### Ethical Guidelines

- Never lock core progression behind purchases. All levels must be completable without spending.
- Extra lives are a convenience, not a requirement. Tune difficulty so free players can succeed with skill.
- Clearly label all purchases. No deceptive pricing or hidden costs.

---

## Performance Considerations

### Lighting Performance

- **Limit active lights.** Dynamic PointLights and SpotLights are expensive. Keep total active light count under 8 per player's visible area.
- **Pre-bake static lighting.** Use SurfaceLight for environmental set dressing that does not need to change at runtime.
- **Disable lights by distance.** Lights beyond 100 studs from the camera should be disabled via a client-side distance check.
- **Flashlight optimization.** Only one SpotLight per player. Disable the SpotLight entirely when the flashlight is off rather than setting Brightness to 0.

### Fog and Draw Distance

- **Use fog to hide draw distance.** Set FogEnd to a value that hides unloaded geometry. Players accept short visibility as a horror mechanic.
- **StreamingEnabled.** Enable workspace streaming with a modest StreamingMinRadius (64-128) and StreamingTargetRadius (256). Horror corridors load fast due to small visible areas.

### Particles and Effects

- **Minimize particle emitters.** Dust particles and fog effects look great but cost frames. Limit to 2-3 active ParticleEmitters visible at once.
- **Use Decals over MeshParts for blood/grime.** Decals are cheaper to render than additional geometry.

### Monster AI

- **Tick rate.** Run AI updates at 10 Hz (task.wait(0.1)), not every frame. Pathfinding is expensive.
- **Limit pathfinding calls.** Cache the computed path and only recompute when the target moves more than 10 studs from the last computed destination.
- **Despawn distant monsters.** If no player is within 200 studs of a monster, pause its AI loop entirely.

### General

- **Anchor static parts.** Every unanchored part costs physics simulation. Anchor all environmental geometry.
- **Merge small parts.** Use Union operations or MeshParts for complex static decorations instead of dozens of individual Parts.
- **Profile regularly.** Use the MicroProfiler (Ctrl+F6) to identify frame time spikes from lighting, physics, or script execution.

---

## Launch Checklist

### Scare Design

- [ ] Jumpscare timing is earned, not random. Each scare follows a buildup of tension.
- [ ] No two jumpscares fire within 30 seconds of each other (cooldown enforced).
- [ ] At least 3 "fake scares" (tension with no payoff) per level to keep players on edge.
- [ ] Monster encounters feel dangerous but escapable. Players who pay attention survive.

### Sound Design

- [ ] Ambient drone loops seamlessly with no audible seam.
- [ ] Quiet-to-loud dynamic range is extreme. Ambient at 0.2-0.4 volume, stingers at 2.0-3.0.
- [ ] Positional audio for monster footsteps (use Sound parented to monster's HumanoidRootPart).
- [ ] Environmental sounds (dripping water, creaking wood, distant screams) placed throughout levels.
- [ ] Heartbeat sound triggers when monster is within hearing range.

### Playtesting

- [ ] Watch at least 10 first-time players. Note where they get confused, bored, or desensitized.
- [ ] Verify every hiding spot works — monster searches then gives up reliably.
- [ ] Confirm flashlight battery drain feels fair. Players should run out occasionally, not constantly.
- [ ] Test on low-end devices (mobile, older PCs). Ensure fog hides pop-in and frame rate stays above 30.
- [ ] Verify all key/door combinations work. No softlocks where a key is unreachable.

### Atmosphere

- [ ] Each level has a distinct color palette and fog density.
- [ ] Atmosphere transitions are smooth (no jarring snaps between presets).
- [ ] "Safe rooms" exist where the player can catch their breath — critical for pacing.
- [ ] Darkness is the primary fear tool, not gore or graphic content (Roblox-appropriate).

### Technical

- [ ] All remote events are validated server-side. Clients cannot grant themselves keys or skip levels.
- [ ] Monster kill detection is server-authoritative. Clients cannot avoid death by exploiting.
- [ ] StreamingEnabled is on with appropriate radius values.
- [ ] No memory leaks: all cloned instances (shadows, sounds, UI) are destroyed after use.
- [ ] Battery pickups and key items replicate correctly in multiplayer.

### Polish

- [ ] Main menu with atmospheric background and eerie music.
- [ ] Loading screen with lore text or tips.
- [ ] Death screen with "Try Again" and optional revive purchase.
- [ ] End-of-game stats: time survived, keys found, deaths, jumpscares triggered.
- [ ] Badges for completing each level, speed runs, and no-death runs.
