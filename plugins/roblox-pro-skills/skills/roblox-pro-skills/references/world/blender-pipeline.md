<!-- origin: authored -->
# Blender to Roblox: model, texture, export, import

The production path from an empty Blender scene to a MeshPart that survives a phone playtest. Read
this after `art-and-audio-pipeline.md` has decided the asset is worth building; if a part, CSG, or a
licensed Creator Store mesh will do, use that instead. Custom 3D is the most expensive source in the
table, and the easiest to over-apply.

## Contents

1. [Decide the source before you model](#1-decide-the-source-before-you-model)
2. [Non-negotiables](#2-non-negotiables)
3. [Scale and axes](#3-scale-and-axes)
4. [Model](#4-model)
5. [UV](#5-uv)
6. [Texture and PBR](#6-texture-and-pbr)
7. [Rig and skin](#7-rig-and-skin)
8. [Export](#8-export)
9. [Import into Studio](#9-import-into-studio)
10. [Optimize](#10-optimize)
11. [What goes wrong](#11-what-goes-wrong)
12. [Verification gate](#12-verification-gate)
13. [Agent behavior](#13-agent-behavior)
14. [Sources checked](#sources-checked)

## 1. Decide the source before you model

| Source | Use it for | Don't use it for |
|---|---|---|
| Roblox parts and CSG | Blockout, architecture, floors, walls, simple props with exact collision | Hero silhouettes, organic shapes, detailed machinery |
| Creator Store mesh (check the licence) | Hero props when the style already fits | A style you then have to fight; unchecked licences |
| Blender from scratch | The asset the game's identity depends on: a signature vehicle, a character, a landmark | Anything a part can do at 10% of the cost |
| Concept image → image-to-3D → Blender | Blockout and shape exploration | Shipping raw output: topology, UVs, and watertightness are not production-ready |

Rules that save the most time:

- **One approved sample, then batch.** Get one model in the game, at gameplay distance, on a phone,
  before making the other nineteen.
- **Postcards before polygons.** Two or three concept images per asset or zone, approved before any
  3D spend. Show the cost to convert.
- **A mesh is not a texture.** If the detail can be painted, paint it. Triangles are for silhouette
  and deformation, not for screws and panel lines.

## 2. Non-negotiables

These are the official limits that reject imports or break rendering. They are not style advice.

| Constraint | Limit | What happens when you ignore it |
|---|---|---|
| Triangles per mesh | **20,000 maximum** | The importer rejects the mesh; split it or decimate |
| Topology | Watertight, no exposed holes or backfaces, volume, quads where possible | Shading artifacts, failed imports, collision holes |
| Materials | **One material per mesh** | Extra slots collapse or split unpredictably; bake to one atlas |
| UVs | **One UV set**, all coordinates in 0:1; overlaps allowed | A second set is ignored; out-of-range UVs sample the wrong texels |
| Bone influences | **4 per vertex maximum**, no influences on the root | Rig deforms wrong or is rejected |
| Bone transforms | Frozen, scale 1,1,1, rotation 0,0,0; root at 0,0,0 | The rig explodes or drifts on import |
| Animation | **One track per export** | Extra tracks are dropped |
| Textures | Up to 4096×4096 general; PBR maps budget to **1024×1024** | Memory cost and downsampling; mobile suffers first |
| Normal maps | **OpenGL tangent space** | Lighting looks inverted or flat |
| Single UV/material/rig set | One set per component | Studio does not merge multiple sets for you |

The 20,000-triangle figure is a ceiling, not a target. See the budgets in section 4.

## 3. Scale and axes

Scale and axis mistakes are the two failures that waste an afternoon and produce a useless import.
Fix them once, in the scene, before modeling.

### Blender scene setup

1. **Properties > Scene > Units**: set Unit System to **None**, Rotation to **Degrees**.
2. Treat **1 Blender unit = 1 stud**. A 4-stud-wide crate is 4 units wide.
3. **Apply object transforms** before export: `Ctrl+A` > **All Transforms**. Object scale must read
   `1, 1, 1`. Non-uniform scale on a skinned mesh is a classic rig explosion.
4. **Build with the base at Z=0.** Put the 3D cursor at the centre of the bottom face, set the origin
   there, then move the object to the world origin. This origin is for authoring and measurement;
   **Roblox uses the MeshPart's bounding-box centre as its pivot**, so a "base origin" does not
   survive as the pivot. In Studio, seat the part with `CFrame.Y = Size.Y / 2`. If a game system
   needs a base pivot, add an Attachment at the base and use its world CFrame.
5. Keep the asset at world origin, facing **-Y** in Blender if you use the standard export below.
   Verify the facing with a one-sided test texture, not by memory.

### FBX export settings

| Blender export field | Value | Why |
|---|---|---|
| Include > Limit to Selected Objects | On | Stops stray cameras, lights, and backups from shipping |
| Transform > Apply Scalings | **FBX Unit Scale** | Keeps 1 unit = 1 stud; the recommended fix |
| Transform > Forward | **Z Forward** | Matches Studio's Front |
| Transform > Up | **Y Up** | Matches Studio's Top |
| Armature > Add Leaf Bones | **Off** | Extra end bones confuse the rig |
| Animation > Bake Animation | On only when exporting animation | Off for static meshes; on for constraints/drivers |
| Path Mode | **Copy** | Textures travel with the file |
| Embed Textures | **On** | One-file handoff; keep the source PNGs anyway |

Do not combine FBX Unit Scale with a Scene Unit Scale of 0.01. Pick one method. Mixing them is how a
model arrives at 1/100 scale.

### Studio import settings

| Studio importer field | Value |
|---|---|
| File > Transform > World Forward | **Front** |
| File > Transform > World Up | **Top** |
| File > Geometry > Scale Unit | **Stud** |
| File > Geometry > Merge Meshes | **Off** (keep parts separate) |
| File > General > Insert Using Scene Position | Only when placement matters |
| File > General > Import Only as Model | On when grouping multiple objects |
| File > General > Upload to Roblox | On when the asset needs a reusable asset ID |

### Prove the scale

Import a 4×1×4-stud block and an R15 dummy. Measure the block's `Size` property, not its appearance
next to the dummy. Then measure the asset the same way. If the asset is 100× too big, the FBX unit
setting is wrong; if it is 0.01×, someone applied the scene-unit method twice.

glTF also imports into Studio and avoids the FBX unit-scale trap for static meshes. FBX remains the
safer choice for rigged, skinned, or animated assets because it carries the rig and influences in one
file.

### Pivot and seating

The importer keeps the size but **puts the MeshPart pivot at the centre of its bounding box**. A
model authored with its base at Z=0 therefore arrives half-buried if you set `CFrame.Y = 0`. Seat it
with `CFrame.Y = Size.Y / 2`, or use the Importer's **Insert Using Scene Position** so placement comes
from Blender. For a base pivot in game code, add an Attachment at the base; do not rely on the DCC
origin.

Evidence from a 9.2 × 9.4 × 20.4-stud test truck: after import, `CFrame = (0, 0, 0)` left the lower
half below the baseplate; `CFrame.Y = Size.Y / 2` seated it correctly, with the top at 9.4 and the
wheels at 0.

## 4. Model

### Blockout in Studio first

Build the doorway, corridor, cover, and sightline with parts. Measure the player, the camera, and the
weapon. Only then model the thing that replaces the blockout. Modeling before the blockout is how you
get a beautiful asset that does not fit the game.

### Topology that imports

- **Quads where possible.** Triangulation happens at export; n-gons hide shading and deformation
  problems until it is too late.
- **Watertight.** No holes, no exposed backfaces, no zero-thickness planes. Check with
  `Select > All by Trait > Non Manifold` and with the audit script.
- **No interior faces.** Delete the geometry the player can never see; it still costs triangles and
  can confuse collision.
- **Support loops at bends.** Elbows, knees, and hinges need geometry to deform; a two-edge bend
  collapses.
- **Recalculate normals outside** (`Shift+N`) and check face orientation in the viewport.
- **Merge duplicate vertices** and delete loose geometry before export.

Flat cards for foliage and cloth violate the watertight rule. If the style needs them, build
double-sided geometry or set `MeshPart.DoubleSided` and accept the overdraw and lighting cost; test on
a phone before shipping a forest of them.

### Split and name

- One mesh object per rigid part. A moving door, wheel, or turret is a separate object; a static wall
  and its trim can be one mesh if they share a material.
- Merge static pieces that share a material to reduce unique MeshParts and draw calls.
- Name consistently: `<Asset>_<Part>` for the mesh, `<Asset>_<Part>_Collision` for an invisible
  collision proxy if you use one. Names survive the importer and make the Explorer readable.

### Triangle budgets

| Asset class | Target | Hard ceiling |
|---|---|---|
| Prop, debris, set dressing | under 500 | 20,000 |
| Vehicle or character | under 3,000 | 20,000 |
| Hero model or signature asset | 5,000–8,000 | 20,000 |

These are per-mesh targets from `art-and-audio-pipeline.md`. A scene budget is the real constraint:
200 copies of an 8,000-triangle mesh is 1.6 million triangles before anything else is on screen.

## 5. UV

- **One UV set.** Studio does not use a second set.
- **All UVs inside 0:1.** Out-of-range coordinates sample the wrong part of the atlas.
- **Overlaps are allowed.** Tiling textures and reused islands are fine; overlapping unique hero
  surfaces can look wrong if you later bake.
- **Texel density:** the official guideline is 256×256 for every 2×2×2 studs of asset. A 20-stud
  object lands at 1024. Match the map size to the object instead of defaulting everything to 4K.
- **Seams on hidden edges.** Put seams under arms, behind ears, along the underside of a vehicle.
- **Pack with margin.** Leave 4–8 pixels at the target resolution so mipmaps and filtering do not
  bleed neighbouring islands into the seam.
- **Use a checker map.** A checker that is square and even everywhere proves the UVs; a stretched
  checker is a texture bug you can see before Studio.

Trim sheets and atlases are the cheapest way to make a kit of props share one texture. Build the
atlas first, then map every prop into it.

## 6. Texture and PBR

Studio supports one basic texture or a `SurfaceAppearance` with five PBR maps. Use PBR when the asset
is close enough for roughness and metalness to read; use a single color texture for distant props.

| Map | Content | Color space | Notes |
|---|---|---|---|
| ColorMap (albedo) | Base color, optional alpha | sRGB | No baked lighting or strong shadows |
| Normal | Tangent-space normals | Non-Color | **OpenGL** format; flat is RGB 127,127,255 |
| Roughness | Grayscale | Non-Color | 0 = glossy, 1 = matte |
| Metalness | Grayscale | Non-Color | Mostly 0 or 1; partial values fake satin |
| Emissive mask | Grayscale | Non-Color | Tint and strength are set in Studio |

Practical rules:

- **Same size for every map.** Studio samples all maps on the color map's pixel grid.
- **Power of two.** 256, 512, or 1024. PNG is the safe handoff format.
- **1024 is the PBR budget.** Larger maps get downsampled and cost memory before they help.
- **Bake, don't paint lighting.** Bake high-poly detail into the normal map and procedural color into
  albedo; do not bake shadows or highlights into albedo, because the game's lighting will fight them.
- **Roblox uses the metalness workflow**, not specular/gloss. A specular map is not a substitute for
  roughness.
- **Name the maps** `<Asset>_Color.png`, `<Asset>_Normal.png`, `<Asset>_Rough.png`,
  `<Asset>_Metal.png`, `<Asset>_Emissive.png`. The handoff stays readable and the importer has fewer
  surprises.
- **Check in neutral light first**, then in the actual zone. A texture that looks right in Blender's
  render can look washed out under Roblox's lighting.

Alpha is a rendering decision, not a free cutout. Set `SurfaceAppearance.AlphaMode` deliberately:
`Overlay` reveals the mesh color, `Transparency` cuts the surface, and `TintMask` tints selectively.
Foliage and lace with hard alpha edges work best with `MeshPart.Transparency = 0`; soft gradients need
at least 0.02. Test the result on mobile, where overdraw is most expensive.

## 7. Rig and skin

Skip this section for a rigid prop. A prop is a MeshPart, not an armature.

If the asset animates:

1. **Apply the armature object transform** and clear the pose before export. Bones must have scale
   `1,1,1` and rotation `0,0,0`; the root sits at `0,0,0`.
2. **Do not weight the root bone.** Root influences are rejected or cause drift.
3. **Limit influences:** Weight Paint > Weights > **Limit Total** = 4, then **Normalize All**. Check
   every vertex; the audit script reports any vertex over four.
4. **Keep symmetry** where the design allows. Asymmetric weighting on a symmetric rig is a common
   source of shoulder and hip collapse.
5. **One animation track per export.** If you need an idle and a walk, export two files.
6. **Bake** constraints, drivers, and physics into the action before exporting. Test the result in
   Studio's Animation Editor, not only in Blender's timeline.

For R15 characters and avatar accessories, the character-body and accessory specifications are
stricter than the generic mesh rules. Follow those pages when the asset is an avatar item; do not
assume the generic 20,000-triangle budget applies.

## 8. Export

Before clicking Export:

- [ ] Object transforms applied; scale reads 1,1,1
- [ ] Base at Z=0; object at world origin for measuring
- [ ] One material per mesh, one UV set
- [ ] Triangles at or under the target and under 20,000
- [ ] No non-manifold edges, loose vertices, or interior faces
- [ ] Normals recalculated outside
- [ ] Textures packed or embedded; source PNGs kept outside the export folder
- [ ] Only the asset selected; no cameras, lights, or backup objects

Use the FBX settings in section 3. For a static mesh, glTF is also acceptable and avoids the FBX
unit-scale trap; verify the imported size either way.

After export, reopen the FBX in a clean Blender scene (or import it into an empty Studio place) and
check the size against a known 4-stud block. An export that has not been re-imported is unverified.

## 9. Import into Studio

1. **File > Import 3D** for a single asset. Use the Asset Manager for bulk images and audio; it does
   not support rigged or animated meshes.
2. **Preview before import.** The importer flags texture, rig, skinning, and animation problems. Read
   the flags; do not click through them.
3. Set the transform and geometry fields from section 3.
4. **Rename** the imported object and put it in a stable place: `ReplicatedStorage.Assets` for shared
   assets, or a Studio-only folder for map dressing. Keep assets **out of every Rojo-managed path**,
   or the next sync deletes them.
5. **Seat it.** The pivot is the bounding-box centre, so set `CFrame.Y = Size.Y / 2` (or import with
   scene position). Check that the base rests on the floor instead of half-buried.
6. Set the MeshPart properties:

| Property | Guidance |
|---|---|
| `Anchored` | On for static dressing; off only for physics props |
| `CanCollide` | Off for pure visuals; use invisible collision parts for walkable surfaces |
| `CanTouch` / `CanQuery` | Off when nothing needs the touch or raycast; fewer queries |
| `Massless` | On for cosmetic attachments that should not affect assembly mass |
| `CollisionFidelity` | See the table below |
| `RenderFidelity` | Automatic unless you have a measured reason |

### Collision fidelity

| Value | Use for | Cost |
|---|---|---|
| **Box** | Debris, small props, non-interactive dressing | Cheapest |
| **Hull** | Crates, simple convex props | Cheap |
| **Default** | Most environment pieces with concavity | Moderate |
| **PreciseConvexDecomposition** | Stairs, ramps, complex walkable shapes | Most expensive; slower to compute |
| **Tunable** | Default is close but snags; tune the precision slider | Moderate, adjustable |

Collision is a separate design decision from the visual mesh. A detailed hero asset can use a simple
invisible collision proxy; a simple-looking mesh can have terrible collision if you leave it on
`Precise`. Walk, jump, and slide along every surface a player can touch. Never set
`PreciseConvexDecomposition` on every prop "to be safe"; it is the opposite of safe for performance.

### Render fidelity

`Automatic` renders the highest detail under 250 studs, medium at 250–500, and lowest beyond 500. That
is usually the right choice. Set `RenderFidelity` explicitly only when the asset is always seen at a
distance and you have measured the saving.

### Author an LOD set for repeated assets

`RenderFidelity` switches between the one mesh the importer produced. For assets that repeat across
a map, author explicit variants in Blender and swap them yourself:

- **High** — the hero mesh, the budget numbers above.
- **Low** — a decimated variant at 10–20% of the triangle count. Decimate, keep UVs and the same
  texture; do not rebuild UVs, or the two variants will not share the atlas.
- **Swap rule** — a distance threshold around the `RenderFidelity` breakpoints (250/500 studs), or
  StreamingEnabled's `ModelStreamingMode` so the low variant is what streams in first.

The swap must be invisible at gameplay distances. Compare both variants at the threshold in Studio,
not in Blender.

### Collision proxy for walkable surfaces

For stairs, ramps, and any surface a player walks on, ship the visual mesh with `CanCollide = false`
plus a separate invisible part or a low-poly proxy mesh set to **Box** or **Hull**. Mesh
`PreciseConvexDecomposition` on a walkable shape is the most expensive fidelity and still snags;
invisible primitives do not. Name the proxy `<Asset>_<Part>_Collision` so the Explorer pairing is
obvious.

### PBR in Studio

Add a `SurfaceAppearance` child to the MeshPart, assign the five maps, and set `AlphaMode`. If the
mesh also has a `MaterialVariant`, Studio applies the `SurfaceAppearance` maps but keeps the
variant's physical properties. For pixel art, set `ResampleMode` to `Pixelated`; keep every map the
same size as the color map.

## 10. Optimize

- **Budget the scene, not just the mesh.** Count instances × triangles. A 5,000-triangle prop placed
  300 times is 1.5 million triangles.
- **Merge static geometry** that shares a material. Fewer unique MeshParts and textures means fewer
  draw calls.
- **Atlas textures** and reuse maps with `SurfaceAppearance.Color` tinting instead of uploading a new
  color map per variant.
- **Keep collision simple.** Invisible primitives for floors, walls, and stairs are often cheaper and
  more predictable than mesh collision.
- **Don't ship the hero mesh everywhere.** If a 20,000-triangle asset repeats, make a lower-poly
  variant for the copies the player sees at distance.
- **Watch transparency.** Alpha cards, foliage, and glass cost overdraw; a screen full of them is a
  mobile frame-rate problem.
- **Measure before and after** with MicroProfiler and Developer Stats. A screenshot is a visual
  check, not a performance result.

Streaming helps client memory on large maps, but it does not make a 200,000-triangle view cheap.
Profile with the streaming radius and device class you actually ship.

## 11. What goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| Model is 100× too large or too small | FBX unit scale mixed with scene unit scale | Use **FBX Unit Scale** only; apply transforms; measure a 4-stud block |
| Model lies on its side or faces backwards | Axis mismatch | Export Forward Z / Up Y; import Front / Top; verify facing |
| Imported mesh floats or sinks by half its height | Pivot is the bounding-box centre, not the Blender base origin | Seat with `CFrame.Y = Size.Y / 2`; add an Attachment for a base pivot |
| Mesh is black, invisible, or inside-out | Flipped normals, missing material, or zero alpha | Recalculate normals outside; assign a material; check alpha |
| Textures are missing after import | Paths not copied, textures not embedded, images not packed | Path Mode Copy, Embed Textures, keep PNGs beside the FBX |
| Texture is stretched or blurry | UV scale wrong, texel density too low, non-power-of-two | Checker map, re-unwrap, match map size to object size |
| Surface looks washed out or too shiny | Lighting baked into albedo, wrong color space, roughness too low | Flat albedo, Non-Color data maps, raise roughness |
| Importer rejects the mesh | Over 20,000 triangles, non-manifold, zero thickness, too many influences | Audit with `tools/audit_blender_asset.py`; split or clean |
| Rig explodes or drifts | Unapplied scale, bones not at rest, root weights, over four influences | Apply transforms, clear pose, remove root weights, Limit Total 4 |
| Animation is missing | Bake Animation off, multiple actions, no armature modifier | Bake the action; one track per export; check the modifier |
| Player snags on a mesh | Default or Precise collision on a decorative prop | Box or Hull; invisible collision proxy for walkable surfaces |
| Asset disappears after a Rojo sync | It was placed inside a Rojo-managed path | Keep imports in a Studio-only folder or `ReplicatedStorage.Assets` |
| Looks different in-game than in Blender | Different lighting, color space, or alpha mode | Check in the actual zone, on phone and desktop, under the game's lighting |

## 12. Verification gate

A successful import is **Static-check passed**, not **Visual-checked**. Report each row truthfully.

- [ ] **Size proof:** a 4×1×4-stud block and an R15 dummy; the asset's `Size` property matches the
  design. Evidence: the numbers, not a screenshot alone.
- [ ] **Seating:** the base rests on the floor. With a centred pivot, `CFrame.Y = Size.Y / 2`; no
  half-buried or floating mesh. Evidence: the before/after Y values.
- [ ] **Mesh audit:** `blender --background <asset>.blend --python tools/audit_blender_asset.py`
  reports 0 failures: triangles, non-manifold edges, UV sets, UV range, scale, influences.
- [ ] **Texture check:** all five maps present, same size, correct color space, no missing images.
- [ ] **In-place visual:** the asset in its actual zone, under the game's lighting, on phone and
  desktop. Evidence: captures from both.
- [ ] **Collision:** walk, jump, and slide along every touchable surface; no snags, no falling
  through, no invisible walls where the visual says otherwise.
- [ ] **Performance:** the shipped instance count in the actual scene; MicroProfiler capture before
  and after. State the device class.
- [ ] **Handoff:** `.blend`, source textures, exported FBX/glTF, and a one-paragraph note in
  `art/<asset>/` saying what was baked, what was decimated, and what remains unverified.

Vocabulary: `Implemented` (the asset exists), `Static-check passed` (the audit and import checks
pass), `Tested` (collision and behaviour observed), `Visual-checked` (captures in the target zone),
`Unverified` (anything you could not run). Do not upgrade a row without evidence.

## 13. Agent behavior

- **Check whether Blender exists before promising to model.** `blender --version` is the first
  command. If it is absent, write the `bpy` script and the checklist, and mark the work unexecuted.
- **Never edit the only copy of a `.blend`.** Save a copy next to it before any script that changes
  geometry, materials, or the armature.
- **Inspect an owner-supplied file before touching it:** units, object scale, modifiers, material
  slots, armature, and whether the meshes are already watertight.
- **Do not ship raw image-to-3D output.** It needs retopology, UVs, watertight cleanup, and a
  triangle audit first.
- **Do not claim visual quality from a successful import.** Import success proves the file parsed,
  not that the asset looks right in the game.
- **After import, check the pivot and seating.** A correct `Size` with a half-buried base is a pivot
  bug, not a scale bug. Seat with `CFrame.Y = Size.Y / 2` and record the before/after Y.
- **Keep source assets outside Rojo sync paths.** Put them in `art/<asset>/` with the `.blend`,
  textures, and exports; only the imported MeshPart lives in Studio.
- **Record the Blender version and export settings** in the asset note. A file that imports today can
  fail after an exporter default changes.

## Sources checked

- Roblox modeling specifications: <https://create.roblox.com/docs/art/modeling/specifications>
- Blender/Maya export settings: <https://create.roblox.com/docs/art/modeling/export-requirements>
- Meshes and import: <https://create.roblox.com/docs/parts/meshes>
- Texture specifications: <https://create.roblox.com/docs/art/modeling/texture-specifications>
- PBR textures: <https://create.roblox.com/docs/art/modeling/surface-appearance>
- Blender setup, scale, and axes: <https://create.roblox.com/docs/art/blender>

Checked 2026-12-13. Re-check the limits when a release adds a new importer or changes a texture
budget; the audit script is the fast way to catch a regression.

The export and import settings in this file were executed end-to-end on 2026-12-13: Blender 4.3.2,
a 364-triangle mesh with one 1024×1024 embedded texture, FBX Unit Scale / Z Forward / Y Up, uploaded,
and loaded as a MeshPart at 9.2 × 9.4 × 20.4 studs. The size and texture survived; the pivot did not
— that is why section 3 tells you to seat with `CFrame.Y = Size.Y / 2`. A marked capture in the test
zone showed the wheels at the base and the awning/sign above the roofline, so orientation is checked;
colour under the desktop renderer is not.

## Related

- `references/world/art-and-audio-pipeline.md` — source choice, batch import, attachments, audio
- `references/world/current-api.md` — building and dressing worlds with code
- `references/performance/guide.md` and `references/performance/profiling.md` — measuring the result
- `references/studio/scene-spec.md` — specifying a map before modeling it
- `tools/audit_blender_asset.py` — the audit invoked in the verification gate
