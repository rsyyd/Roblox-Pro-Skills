<!-- origin: authored -->
# Social: leaderboards, multiplayer, live events

Three surfaces owners ask for late and misunderstand most often. Each has a shape that ships.

## Explain the two kinds of leaderboard before building one

1. **In-game leaderboards, the real ones.**
   - The server writes each player's value to an **OrderedDataStore** (`LB_Best_v1`,
     `LB_LifetimeCoins_v1`, …), key `tostring(userId)`, written only when the value goes up.
   - Every server reads the same store, so the board is global and all-time.
   - Refresh the top N about once a minute into `ReplicatedStorage` as a JSON string value.
   - Show them as 3D boards at spawn, and in a settings page with tabs, the top 10, and "YOU: value
     (#rank)".
   - Never write sandboxed or test profiles. Empty in Studio when opened from a local file.
2. **Creator Hub leaderboard, the optional extra.**
   - Creator Hub > Creations > the game > Configurations > Leaderboard > Create.
   - Name, ordered data store set to the **exact** store name, key template matching what the game
     writes, scope `global`, unit.
   - **Only one can be active.** Create the others switched off.
   - It reads the game's store so Roblox can display it; it stores nothing itself.
   - Needs Creator Hub access (R10): signed-in browser, or exact click steps.

Prevents: "I meant the leaderboard in Creator Hub… I thought you had access".

## Multiplayer presentation

- **Shared start, other players as ghosts.** Everyone launches from one spot; other players are
  see-through and offset a few studs to the side. This replaced twelve side-by-side lanes, which looked
  cluttered.
- **Server size** is Creator Hub > Places > Access > Maximum Visitor Count. It cannot be set from code;
  Open Cloud needs `universe.place:write` to change it.
- **Server races** on a timer: a slim join bar, racers recalled, a three-two-one countdown that ignores
  early starts, and prizes scaled to each player's last run. Allow one player in Studio for testing.
- **Friends and groups**: a small coin bonus with a friend in the server; a group bonus behind a group
  id, hidden while the id is 0 (a group costs Robux to create, so that is the owner's job).
- **VIP look** on the character, tagged above the head, plus a crown on the boards. Remember VIPs in a
  small DataStore so offline VIPs still show crowns.

## Live events

- An owner-only admin panel starts events: weather multipliers, currency rain, sky changes. Every knob
  lives in Config.
- Broadcast with MessagingService, **guarded by `RunService:IsStudio()`**. A Studio test once reached
  live servers.
- Effects follow the camera. Tune by watching: too weak, then a blizzard, then somewhere usable.
- Event-only currency needs an off-season use, or it becomes dead weight
  (`references/monetization/economy-balance.md`).

Related: `references/data/ordered-and-cross-server.md`, `references/networking/players-teams.md`,
`references/rigs/cost-and-data-safety.md`, `references/monetization/publishing-store.md`.
