<!-- origin: legacy-lessons -->
# Data: Best Practices

> Persistence best practices, anti-patterns, and data-loss sharp edges.
> Verify against current docs before relying on details.

## Best Practices

### Auto-Save Interval

Save every 5 minutes (300 seconds). This balances data safety against rate limits.

```luau
local AUTO_SAVE_INTERVAL = 300

task.spawn(function()
    while true do
        task.wait(AUTO_SAVE_INTERVAL)
        for player, _data in playerDataCache do
            task.spawn(savePlayerData, player)
        end
    end
end)
```

### Save on PlayerRemoving

Always save when a player disconnects:

```luau
Players.PlayerRemoving:Connect(function(player: Player)
    savePlayerData(player)
    playerDataCache[player] = nil
end)
```

### BindToClose Handler (Critical)

`game:BindToClose` fires when the server is shutting down. You have **30 seconds** to save all data before the server terminates. Use `task.spawn` for parallel saves.

```luau
-- Complete BindToClose handler
game:BindToClose(function()
    -- If running in Studio, don't wait long
    if game:GetService("RunService"):IsStudio() then
        task.wait(1)
        return
    end

    local finished = Instance.new("BindableEvent")
    local allPlayers = Players:GetPlayers()
    local remaining = #allPlayers

    if remaining == 0 then
        return
    end

    for _, player in allPlayers do
        task.spawn(function()
            -- Save player data
            savePlayerData(player)

            remaining -= 1
            if remaining <= 0 then
                finished:Fire()
            end
        end)
    end

    -- Wait for all saves to complete, or timeout after 25 seconds
    -- (leave 5-second buffer before the 30-second hard limit)
    task.delay(25, function()
        finished:Fire()
    end)

    finished.Event:Wait()
    finished:Destroy()
end)
```

### Retry Failed Saves

```luau
local MAX_RETRIES = 3
local RETRY_DELAY = 2

local function saveWithRetry(player: Player): boolean
    for attempt = 1, MAX_RETRIES do
        local success = savePlayerData(player)
        if success then
            return true
        end

        if attempt < MAX_RETRIES then
            warn(`[DataStore] Retry {attempt}/{MAX_RETRIES} for {player.Name}`)
            task.wait(RETRY_DELAY * attempt) -- Exponential-ish backoff
        end
    end

    warn(`[DataStore] All retries failed for {player.Name}`)
    return false
end
```

### Validate Data Before Saving

```luau
local function validateData(data: { [string]: any }): boolean
    if typeof(data) ~= "table" then
        return false
    end

    -- Check critical fields exist and have correct types
    if typeof(data.Cash) ~= "number" or data.Cash < 0 then
        return false
    end

    if typeof(data.Level) ~= "number" or data.Level < 1 then
        return false
    end

    return true
end

local function safeSave(player: Player)
    local data = playerDataCache[player]
    if not data or not validateData(data) then
        warn(`[DataStore] Invalid data for {player.Name}, skipping save`)
        return
    end

    savePlayerData(player)
end
```

---

## Anti-Patterns

### Saving Too Frequently

**Wrong:**
```luau
-- DO NOT DO THIS: saving on every coin pickup
coinTouched:Connect(function(player)
    player.Data.Cash += 1
    dataStore:SetAsync("Player_" .. player.UserId, player.Data) -- Rate limit hit
end)
```

**Right:** Modify in-memory data immediately, rely on periodic auto-save.

**DataStore rate limits:** `60 + numPlayers * 10` requests per minute per DataStore. With 50 players, that is 560 requests/min total -- or about 11 per player per minute. Saving once per 5 minutes uses only 0.2 per player per minute.

### Not Handling DataStore Errors

**Wrong:**
```luau
-- DO NOT DO THIS: unprotected call
local data = dataStore:GetAsync(key) -- Will error and break the script
```

**Right:**
```luau
local success, data = pcall(function()
    return dataStore:GetAsync(key)
end)

if not success then
    warn("DataStore error:", data)
    -- Handle gracefully
end
```

### Storing Instance References

**Wrong:**
```luau
-- DO NOT DO THIS: Instances are not serializable
data.Weapon = workspace.Sword -- Will fail or produce garbage
data.Character = player.Character -- Same problem
```

**Right:** Store serializable identifiers.
```luau
data.WeaponId = "IronSword"
data.EquippedSlots = { "Helmet_01", "Armor_03" }
```

### Exceeding Key Size Limits

| Limit | Value |
|-------|-------|
| Key name length | 50 characters |
| Value size per key | 4,194,304 bytes (4 MB) |
| DataStore name length | 50 characters |

If you're approaching 4 MB, split data across multiple keys:

```luau
-- Split by category
local coreStore = DataStoreService:GetDataStore("PlayerCore")
local inventoryStore = DataStoreService:GetDataStore("PlayerInventory")
local questStore = DataStoreService:GetDataStore("PlayerQuests")
```

---

## Sharp Edges

### Rate Limits

DataStore requests are throttled per-server, not per-player:

| Operation | Budget per Minute |
|-----------|-------------------|
| GetAsync | 60 + numPlayers * 10 |
| SetAsync / UpdateAsync | 60 + numPlayers * 10 |
| GetSortedAsync | 5 + numPlayers * 2 |
| SetAsync on OrderedDataStore | 5 + numPlayers * 2 |

Exceeding these results in requests being queued or erroring. Plan save intervals accordingly.

### Eventual Consistency

DataStore reads are eventually consistent. After a `SetAsync`, a `GetAsync` from another server may briefly return stale data. `UpdateAsync` on the same key is atomic within a single call, but across keys or across servers there is no transaction guarantee.

### BindToClose 30-Second Timeout

When a Roblox server shuts down, `BindToClose` callbacks are given at most **30 seconds** to finish. After that, the server process is killed regardless. If you have many players, you MUST save in parallel using `task.spawn`, not sequentially.

```luau
-- BAD: Sequential saves with 50 players could take > 30 seconds
for _, player in Players:GetPlayers() do
    savePlayerData(player) -- Each call might take 0.5-2 seconds
end

-- GOOD: Parallel saves complete in the time of the slowest single save
for _, player in Players:GetPlayers() do
    task.spawn(savePlayerData, player)
end
task.wait(25) -- Wait with buffer
```

### Data Loss from Race Conditions Without Session Locking

Without session locking (i.e., using raw DataStore), the following scenario causes data loss:

1. Player leaves Server A. `PlayerRemoving` fires, save begins.
2. Player joins Server B before Server A's save completes.
3. Server B loads stale data (Server A hasn't finished writing yet).
4. Server A finishes saving. Server B later saves its stale copy, overwriting Server A's save.

**Mitigation:** Use ProfileService (preferred) or implement manual session locking with `UpdateAsync` by writing a lock field containing the server's `game.JobId` and checking it before loading.

### Studio Testing Gotchas

- `PlayerRemoving` does NOT fire when you press Stop in Studio. Data will not save on exit during testing unless you also test via `BindToClose`.
- DataStore calls fail in Studio unless **Enable Studio Access to API Services** is checked in Game Settings > Security.
- Studio and live game share the same DataStore if using the same place. Use different DataStore names or a prefix for testing:

```luau
local RunService = game:GetService("RunService")
local PREFIX = RunService:IsStudio() and "Dev_" or ""
local dataStore = DataStoreService:GetDataStore(PREFIX .. "PlayerData_v1")
```

### Other Pitfalls

- **NaN values:** If a NaN (not a number) sneaks into your data (e.g., `0/0`), `SetAsync`/`UpdateAsync` will error silently or corrupt the entry. Validate numeric fields.
- **Empty tables:** An empty table `{}` can deserialize as either an array or a dictionary depending on context. Be consistent.
- **Key naming:** Keys are case-sensitive. `"Player_123"` and `"player_123"` are different keys. Standardize your key format.
- **UpdateAsync callback:** The callback passed to `UpdateAsync` must be pure (no yields, no side effects). It may be called multiple times if there is contention. Return `nil` to cancel the update.
