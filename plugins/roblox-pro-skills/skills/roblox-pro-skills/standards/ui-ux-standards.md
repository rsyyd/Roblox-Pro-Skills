# Standard: Visual Quality Bar

<!-- origin: authored -->
<!-- confidence: design baseline; thresholds are conventional UI/accessibility values -->

A game that is functional but visually flat reads as "made in a day". The bar below is the minimum
for anything a player sees. It applies to UI, world, effects, and pacing of feedback.

## UI bar

- **Alignment**: every element snaps to one grid (8 px base, 4 px for tight rows). Mixed paddings
  are visible immediately and look cheap.
- **Hierarchy**: one primary action per screen; secondary actions are visibly quieter (weight,
  contrast, size). Two equally loud buttons is a design bug.
- **Scale, not offset**: layout uses `UDim2.fromScale` with constraints (`UIAspectRatioConstraint`,
  `UISizeConstraint`); pure offset breaks on every other screen size.
- **Safe areas**: `ScreenInsets = CoreUISafeInsets` alone does NOT move content on current engine
  builds (measured 2026-12-11, Android viewport, inset 58: TopBar stayed at Y=8). Pad explicitly from
  the real inset: `root.UIPadding.PaddingTop = UDim.new(0, GuiService:GetGuiInset().Y + 8)`, and keep
  `IgnoreGuiInset = false`. Nothing critical under the notch or the top bar. Full evidence:
  `docs/ui-claim-verification.md`.
- **Contrast**: body text ≥ 4.5:1 against its background; large text ≥ 3:1. Check the actual hex
  values, not intuition.
- **Text**: fixed `TextSize` + `AutomaticSize` where possible; `UITextScale`-style scaling only inside
  constrained boxes. No text below 14 px on phone.
- **Type ramp**: at most 4 text sizes (e.g. 32 title / 20 heading / 16 body / 13 caption) and at most
  2 font families.
- **Color ramp**: one accent color, one neutral ramp (5 steps), semantic colors only for
  success/warning/error. More accents = no accent.
- **Targets**: touch targets ≥ 44×44 px effective; spacing between buttons ≥ 8 px.
- **Motion**: transitions 120–220 ms with ease-out; never animate layout-causing properties
  (`Size`/`Position` on many siblings) — use `UIScale`/`CanvasGroup` where possible.
  Respect the player's reduced-motion setting (`@ReducedMotionEnabled{True}` style query): swap
  movement for fades and keep the state change legible.
- **States**: every interactive element has rest / hover (desktop) / pressed / disabled. Missing states
  is the most common "AI-made" tell.
- **Consistency**: same corner radius, same stroke thickness, same shadow, same icon weight.

## World bar

- **Scale**: doors ~7–9 studs tall for humanoids; a map reads at player height first. Walk it before
  styling it.
- **Silhouette and route**: the next objective is visible from the spawn; the route is readable
  without a minimap.
- **Value composition**: one dominant value mass, one secondary, one accent. Flat-lit scenes read as
  placeholder geometry.
- **Color**: fixed world palette (sky, ground, accent) recorded before building; lighting tuned once,
  not per-prop.
- **Clutter control**: < 8 distinct prop types per 100×100 stud area; repetition with variation beats
  one-off props.
- **Grounding**: every prop touches the ground or an anchor; nothing floats by accident (floating by
  design needs a visual reason).

## Feedback bar

- **Input → response < 100 ms**: press feedback (sound/scale) fires locally on the client
  immediately; server confirmation follows.
- **Reward moments**: numbers, particles, and sound together, not one of the three.
  Timing rules and the cost ceiling per screen: `references/animation/effects-library.md`.
- **Failure is obvious**: an error toast names the problem in player language ("Not enough coins"),
  not internals.
- **Cooldown communication**: remaining time visible, not guessed.

## Evidence

Every "done" claim against this bar needs one of:

- a capture at the target viewport (`studio_capture_viewport` when the bridge is available),
- a measured value (contrast, target size, frame time),
- a written before/after when the issue was in motion or pacing.

If none is available, say `Unverified` and name what would evidence it.

Related: `references/ui/patterns.md`, `references/ui/layout.md`, `references/ui/current-api.md`,
`references/world/current-api.md`, `references/rigs/publish-gate.md`.

## Icons and image assets

Icons are image assets referenced by `rbxassetid://`, never emoji or text glyphs standing in for
art. The pipeline that keeps them consistent:

- **Source**: draw them yourself, commission them, use licensed packs, or generate them — but only
  ship art you have the right to use (keep a `CREDITS.md` in the game repo). Roblox Marketplace
  assets carry their own usage terms.
- **Format**: square PNG, transparent background, 1:1, exported at 256 px and downscaled by the UI
  (not upscaled). No baked shadows or text inside the icon; the UI supplies those.
- **Set consistency**: one visual weight (line vs filled), one corner-radius language, one palette
  accent, one padding ratio (~8% of the canvas). Mixed weights is what makes an icon row look
  assembled rather than designed.
- **Naming and upload**: `icon_<category>_<name>.png`, uploaded together as a batch
  (`upload_assets` in Rustudio; the Studio asset manager otherwise), manifest of id → file kept in
  the repo so ids are reproducible.
- **Display**: `ImageLabel` + `ImageColor3 = Color3.new(1,1,1)` (never tint by default),
  `ScaleType = Fit`, `BackgroundTransparency = 1`, `UIAspectRatioConstraint(1)`, and a
  `UICorner` radius that matches the rest of the UI.
- **Slicing**: for bar/panel art use `ScaleType = Slice` with `SliceCenter` set; do not stretch
  9-slice art.
- **Fallbacks**: every `ImageLabel` that can reference a remote id needs a local placeholder and a
  `ContentProvider:PreloadAsync` pass for the visible set, so no empty boxes appear on slow loads.

Icon generation, when used, is a source like any other: record the tool/prompt provenance next to
the file, check the license permits commercial Roblox use, and never let generated art define the
set's palette — the palette is defined first, then the icons follow it.

Related: `references/ui/foundations.md`, `references/ui/patterns.md`,
`references/ui/current-api.md`, `references/studio/rustudio.md` (asset upload).
