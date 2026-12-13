<!-- origin: authored -->
# Studio session workflow

How to work in Studio through the Studio MCP (official, local bridge, or the Rustudio gateway in a
browser): get code in, prove it arrived, keep the session short.

## Getting code into Studio

Pick one route at intake (R0 Q0.2) and stick to it.

- **Rojo live sync.** `rojo serve`, then Studio > Rojo plugin > Connect. Files on disk are the truth.
  - It disconnects silently when Studio restarts or the place reloads.
  - Before saying "done", check that it is connected, or compare a script's `Source` in Studio with the
    file.
  - Error "HTTP requests can only be executed by game server": the plugin was used in Play mode. Stop
    Play, then reconnect.
- **MCP direct.** Write the file on disk first; it stays the source of truth. Then push it into Studio
  by setting `.Source` through `execute_luau`, in Edit mode only.
  - For large files, send diffs: split on blank lines, hash each paragraph in Studio and on disk, and
    replace only what changed.
  - Afterwards, compare a hash of the whole file in Studio with the file.
- **Rustudio gateway** (browser tab). Identify the window with `rstudio_windows` first, then apply one
  intent per undo step and prove each with `play`, `screenshot`, or a capture. See
  `references/studio/rustudio.md`.

**Never report a change as done without verifying that Studio holds it.**

## What the MCP can and cannot do

| Works | Does not |
|---|---|
| Start and stop Play | Publish the place; the owner does File > Publish |
| Read Play output and the console | Real mouse drags or touch into the running game |
| Game-view screenshots when the Studio window is visible | Roblox's top bar and core prompts (purchase, favourite, invite) in screenshots |
| `execute_luau` in Edit mode, or inside Play with care | `execute_luau` in the Edit datamodel while Play runs; stop Play first |
| Click a GUI by instance path | Keyboard input reliably reaching game scripts |
| Insert and search assets | Several clients at once; the owner runs Test > Clients and Servers |
| Open Cloud calls for scopes the owner granted | Place settings without `universe.place:write`; anything that spends Robux |

When keyboard input cannot be simulated, test the logic in the offline runner with a probe that feeds
the same input codes. That is how a "held W loops flips forever" bug was found.

A client `require` in Play is a **separate copy** of a module from the server's. Inspect each side in
its own context.

## Local file versus published place

- Opened from a local `.rbxlx`: place id 0, DataStores off. Every Play is a new player and leaderboards
  show "-". Say so up front.
- Opened from a published place with Game Settings > Security > "Enable Studio Access to API Services":
  real saves. Studio purchases are free test purchases.
- Want a clean player? Change the DataStore name in Config for a test, then change it back before
  publishing. Better: put a "reset my profile" button in the Studio-only dev panel.
- **Roblox treats the creator as owning every pass.** To test buying and resetting, skip the creator's
  automatic grant inside Studio.

## Session checklist

- [ ] Studio signed in, window visible, not minimised.
- [ ] The right place is open: local or published, as needed for what is being tested.
- [ ] Sync route connected.
- [ ] `docs/REVIEW_NOTES.md` read: what is open?
- [ ] Play-tests time-boxed to about two minutes each. Never sit idle holding Studio.
- [ ] Test objects and scripts removed right after the test.
- [ ] The place saved after asset moves. Code on disk needs no save; imported assets do.

## Screenshots and reports

Screenshot the exact thing changed, in Play, at a realistic moment: mid-air, at the bar, in the shop.
Use a phone-sized viewport for HUD work and say if you did not.

```text
Done (3/3):
1. Launch bar hidden until fully pulled back (ChargeUI.luau). Screenshot attached
2. Flips allowed in every hop (RunSim.luau). Test added, 111 passing
3. Landing tolerance 0.07 -> 0.09 turns (~25 -> ~32 degrees) (Config/Physics.luau)
Not checked: real touch drag on a phone.
Placeholders: none new.
You need to: nothing, or File > Publish to Roblox when happy.
```

Related: `references/studio/mcp-orchestration.md`, `references/studio/official-mcp.md`,
`references/design/review-loop.md`, `references/rigs/publish-gate.md`.
