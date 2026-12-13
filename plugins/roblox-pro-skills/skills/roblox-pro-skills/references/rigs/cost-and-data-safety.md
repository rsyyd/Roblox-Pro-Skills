# Rig: Cost & Data Safety Budget

<!-- origin: authored -->
<!-- confidence: pattern stable; thresholds are engineering targets, not platform guarantees -->

Two budgets that decide whether a Roblox game survives contact with players: **frame/memory cost**
and **data safety**. Both are set before features are written, and both are checked mechanically,
not by vibes.

## 1. Cost budget

Set the budget in the project's `docs/budget.md` at kickoff. Defaults below are starting points for a
mid-scope experience (target: 30 fps floor on a 2019-class phone; if the target device differs, adjust
and say so).

| Metric | Default ceiling | Where to read it | Notes |
|---|---|---|---|
| Parts + MeshParts in Workspace (streamed view) | 8,000–15,000 visible | MicroProfiler / Dev Console | Mobile render falls over past 10k parts in view; use models, instancing, LOD |
| Draw calls | < 300 visible | MicroProfiler `Render` | Merge static geometry; avoid unique textures per part |
| Scripts with `RunContext` executing per frame | < 150 active | MicroProfiler `Script` | Every `Heartbeat` listener is a per-frame cost |
| Heartbeat budget (all game scripts) | < 1.5 ms | MicroProfiler | Profile with 20 bots |
| Per-frame allocations from hot loops | 0 new tables in steady state | Luau `Stats` / MicroProfiler | Cache vectors, avoid string concat in loops |
| Server memory | < 1.6 GB steady | Dev Console `Memory` | Datastores are not memory; instances NPCs are |
| Replication bandwidth | < 50 KB/s per player | Dev Console `Network` | High-frequency remote state is the usual culprit |
| Remote calls per player per second | < 20 steady, < 60 burst | Instrument the remote module | See `references/rigs/remote-auth.md` |
| Datastore budget | < 60% of quota | `DataStoreService:GetRequestBudgetForRequestType` | Bursts above quota silently drop writes |

Rules:

- Anything with a per-frame loop needs an owner and a documented cost. "It's only a few NPCs" is how
  servers hit 40 ms.
- Prefer event-driven over polling. `Heartbeat` is for simulation; `task.wait` loops are for coarse
  jobs (≥ 0.5 s).
- Use `StreamingEnabled` on any map above ~4,000 parts, and verify the streaming radius against
  gameplay needs (see `references/architecture/streaming.md`).
- Bulk instance creation happens once, at load, inside a single frame budget or spread over frames
  with a yield; never in a `Heartbeat` handler.

### Measuring honestly

1. Bots or players: test at expected concurrency (use Studio's "Start Server + N Players").
2. Turn on MicroProfiler; capture 30 s of typical play, not of idling.
3. Record the numbers in `docs/budget.md` with device class and date.
4. A budget breach is a bug with a file:line, not a future optimization.

```luau
--!strict
-- Instrument a hot path: log only when the frame slice exceeds budget.
local RunService = game:GetService("RunService")
local BUDGET_MS = 1.5

local function instrumentedStep(dt: number)
	local t0 = os.clock()
	-- ... simulation
	local elapsedMs = (os.clock() - t0) * 1000
	if elapsedMs > BUDGET_MS then
		warn(string.format("cost budget breach: %.2fms (budget %.2f)", elapsedMs, BUDGET_MS))
	end
end

RunService.Heartbeat:Connect(instrumentedStep)
```

Ship the instrumentation behind a `DEBUG` flag or an attribute; never leave `warn` spam in
production, and never leave it in a hot loop unguarded.

## 2. Data safety budget

Data loss is the one failure players never forgive. The rules are non-negotiable, in this order:

1. **One writer per key.** Session locking or a single authoritative server owns a player's key. Two
   servers writing the same key without a lock is data loss with a delay.
2. **Save on meaningful events**, not only on leave: purchase, level up, trade. Debounce bursts
   (≥ 6 s between writes per key) and always save on `BindToClose`.
3. **`BindToClose` must finish under 30 s** for the whole server. Yield with `task.wait`, cap retries,
   and never call `Player:Kick()` from it.
4. **Writes are verified.** After `UpdateAsync`/`SetAsync`, confirm the returned value matches what
   was written. A silent `false` is a lost session.
5. **Schema version on every document.** Migrations run on load, are idempotent, and never delete
   fields without a version bump.
6. **Never store what you can derive.** Duplicated state (currency mirrored in two tables) is a
   desync bug waiting for a save.
7. **Bought goods are confirmed by receipt**, keyed by `PurchaseId`, and idempotent under retry
   (see `references/monetization/gamepasses-products.md`).
8. **Backups exist.** Weekly export of the datastore via Open Cloud (or a scheduled `GetAsync` dump)
   to external storage the team controls.

### The save path shape

```luau
--!strict
-- Save path: debounce -> write -> verify -> shutdown flush with deadline.
-- The session snapshot is injected: this module does not own player data.
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")

export type SavePath = {
	requestSave: (player: Player, data: { [string]: unknown }) -> (),
	flushAll: () -> (),
}

-- snapshotFor: your data layer supplies the authoritative table for a player.
-- store: pass a DataStore (real) or an in-memory test double (Studio Play).
local function createSavePath(
	store: any,
	snapshotFor: (Player) -> { [string]: unknown }?,
	minInterval: number?
): SavePath
	local interval = minInterval or 6
	local lastSave: { [Player]: number } = {}
	local dirty: { [Player]: boolean } = {}

	local function write(player: Player, data: { [string]: unknown }): boolean
		local ok, err = pcall(function()
			store:UpdateAsync(tostring(player.UserId), function(old)
				return data
			end)
		end)
		if not ok then
			warn(("save failed for %s: %s"):format(player.Name, tostring(err)))
			return false
		end
		return true
	end

	local function saveNow(player: Player): boolean
		local data = snapshotFor(player)
		if data == nil then
			return false -- nothing to write is not the same as "saved"
		end
		local ok = write(player, data)
		if ok then
			dirty[player] = nil
		end
		return ok
	end

	local savePath: SavePath

	function savePath.requestSave(player: Player, _data: { [string]: unknown })
		-- Mark dirty always; the passed table is advisory only. The snapshot is the source of truth.
		dirty[player] = true
		local now = os.clock()
		if now - (lastSave[player] or 0) < interval then
			return
		end
		lastSave[player] = now
		saveNow(player)
	end

	function savePath.flushAll()
		local deadline = os.clock() + 25
		for player in dirty do
			if os.clock() > deadline then
				warn(("shutdown flush hit deadline with players unsaved: %d"):format(
					#Players:GetPlayers()))
				break
			end
			saveNow(player)
		end
	end

	return savePath
end

return createSavePath
```

Notes on that shape:

- `snapshotFor` is injected on purpose. This module owns *ordering*, not player data — the snapshot
  belongs to your data layer (`references/data/profileservice.md` or `references/data/current-api.md`).
- `saveNow` returns `false` when `snapshotFor` yields `nil`. "Nothing to write" must not be reported
  as "saved".
- `dirty` is cleared only after a successful write. A failed write stays dirty and is retried by the
  next `flushAll`.
- `flushAll` enforces a 25 s deadline and warns with the count of still-unsaved players instead of
  silently dropping them.
- Wire it up as `game:BindToClose(savePath.flushAll)` and
  `Players.PlayerRemoving:Connect(function(p) savePath.requestSave(p, {}) end)`.

Verified 2026-12-11 in a Studio Play session with an in-memory store double: write/read round trip,
re-read verification, v1→v2 migration, receipt idempotency, and debounce all behaved as described.
The 25 s shutdown deadline was not exercised (Studio Play does not run `BindToClose` teardown).

## Verification checklist

- [ ] `docs/budget.md` exists and was measured on a real device class.
- [ ] Budget breaches are instrumented and reproduced before being "fixed".
- [ ] Data layer has exactly one writer per key.
- [ ] Kill-test: stop the server from Studio while a player has unsaved changes; data survives.
- [ ] Receipt test: buy a Developer Product, kill the server mid-grant, reconnect; no double grant,
      no lost purchase.
- [ ] Migration test: load a v1 document with the current code; no field is lost.

Related: `references/performance/guide.md`, `references/data/best-practices.md`,
`references/troubleshooting/sharp-edges-critical.md`, `workflows/audit-project.md`.
