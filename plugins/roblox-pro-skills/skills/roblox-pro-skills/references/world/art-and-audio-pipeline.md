<!-- origin: authored -->
# Art and audio: sources, batches, fit

An honest table of what each asset source can and cannot do, then the batch process that stops an
import from eating a session.

## Be honest about each source

| Source | Good for | Bad for |
|---|---|---|
| Blender built from scripts | Simple props, debris, quick placeholders, clean-up of other meshes | Hero models: owners called 55 of them "awful" and "AI slop" |
| Roblox parts, Toolbox stand-ins | Grey-box slices | Anything shown as final ("still made of parts") |
| Concept image → image-to-3D → Blender clean-up | Recognisable landmarks, vehicles, characters; quote the credits first | Tight budgets |
| Creator Store and free mesh libraries (check the licence on each) | Hero props; this is the class of model owners kept | Style mismatch unless recoloured with the rest |

## Process

1. **Style lock.** The style point (cartoon / stylised / realistic) and a **one-line theme rule**
   ("everything frozen and snowy") go in the brief and in every asset prompt.
2. **Postcards first.** Two or three concept images per asset or zone, approved before any 3D spend.
   Show the cost to convert.
3. **One sample, then batch.** Get one approved model in-game before generating the rest.
4. **Clean-up targets:**
   - about 5–8K triangles for a hero model, under 3K for a vehicle or character, under 500 for props;
   - one Blender unit = one stud; pivot at the base centre;
   - check facing: many GLBs face backwards, so store a rotation fix per asset;
   - bake a 1024 px texture, and remove loose mesh islands (a loose plate floated off a vehicle once).
5. **Hand-off:** all files for one batch in one folder (`assets/IMPORT_<name>/`) with a numbered
   checklist. Mixed "exports" and "previews" folders with duplicate imports lost an owner an evening.
6. **Import:** File > Import 3D with World Forward = Front, Up = Top, Scale Unit = Stud, Merge Meshes
   off, Anchored on. Rename and move the model to `ReplicatedStorage.Assets` as
   `Name > Name_Node > MeshPart`. Keep assets out of every Rojo path, or a sync wipes them.
7. **Verify in place:** look at each model in its zone through the developer panel; the colour must be
   right on the first look; check size against the fitted size; the importer can drop colours, so colour
   by name suffix (`<Asset>__<PaletteKey>`).
8. **Fallbacks:** the game must run with zero imports. A primitive stand-in is fine for props; for hero
   scenery, showing nothing beats an ugly stand-in.

## Attachments across many models

When cosmetics or upgrades mount on several hulls or characters:

- per-model attach points and a seat offset in Config, plus Studio attributes for quick tuning;
- fit by **raycasting each model**, never by hand-placed offsets (fins under the hull, boosters tucked
  under a wing);
- parts recolour with the livery;
- before "done", render **every model × every part** and every rider. Hands stay on the handlebars.

## Audio

- Ask about the owner's library and meme sounds first (R8). "Get rid of all of your sound effects and
  just use mine" is a whole session of rework.
- Preload and clone sounds before play; late sounds are the most common audio complaint.
- Volumes live in Config, and the owner listens. Several passes came from guessing levels.
- Batch uploads: Roblox caps audio uploads per account per month.
- Keep licence evidence for every sourced sound (CC0 preferred) in `CREDITS.md` next to the game.

Related: `references/animation/sound-camera.md`, `references/reference-games/README.md`,
`references/design/review-loop.md`, `templates/starter-kit/README.md`.

For the full custom-asset path — modeling, UV, PBR maps, FBX export, Studio import, collision, and the
audit gate — see `references/world/blender-pipeline.md`.
