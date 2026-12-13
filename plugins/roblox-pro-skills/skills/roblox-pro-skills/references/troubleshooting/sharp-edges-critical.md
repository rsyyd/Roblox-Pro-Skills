<!-- origin: legacy-lessons -->
# Troubleshooting: Sharp Edges Critical

> Critical production footguns: data loss, currency exploits, receipt handling.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## Table of Contents

| ID    | Severity | Title                                      |
|-------|----------|--------------------------------------------|
| SE-1  | Critical | DataStore Data Loss from Session Handling  |
| SE-2  | Critical | Client-Side Currency Manipulation          |
| SE-3  | Critical | ProcessReceipt Mishandling                 |
| SE-4  | High     | Memory Leaks from Undisconnected Events    |
| SE-5  | High     | RemoteEvent Flooding                       |
| SE-6  | High     | BindToClose Timeout                        |
| SE-7  | Medium   | Part Count on Mobile                       |
| SE-8  | Medium   | Yielding in Module Require                 |
| SE-9  | Medium   | Table Length with Nil Gaps                  |
| SE-10 | Low      | Deprecated wait()/spawn()/delay()          |
| SE-11 | Medium   | Infinite Yield Warning                     |
| SE-12 | Low      | String Patterns vs Regex                   |

---

## SE-1 | Critical | DataStore Data Loss from Session Handling

### Description

When a player server-hops (teleports between places) or rapidly reconnects, the old server
may still be in the middle of saving their data while the new server loads and reads from
the DataStore. This creates a race condition: the new server reads stale data, the old
server overwrites with its version, or both servers write conflicting data. The result is
permanent data loss — items, currency, and progress silently vanish.

### Symptoms

- Players report lost items or currency after teleporting.
- Data reverts to a previous state after server-hopping.
- Intermittent data loss that is nearly impossible to reproduce locally.
- Bug reports spike after adding teleportation features.

### Solution

Use **ProfileService** (or its successor **ProfileStore**) which implements session locking.
A session lock ensures only one server can own a player's data at a time. The new server
waits for the old server to release the lock before loading. If the old server crashes,
the lock expires after a timeout and the new server claims it.

Never roll your own save/load with raw `DataStoreService` for player data unless you
implement session locking yourself.

### Code Example

```luau
-- ServerScriptService/PlayerDataService.luau
-- Using ProfileService for session-locked player data

local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")
local ProfileService = require(ServerScriptService.Libs.ProfileService)

local PROFILE_TEMPLATE = {
    Coins = 0,
    Gems = 0,
    Inventory = {},
    Level = 1,
    Experience = 0,
}

local DATASTORE_NAME = "PlayerData_v1"

local ProfileStore = ProfileService.GetProfileStore(DATASTORE_NAME, PROFILE_TEMPLATE)
local Profiles: { [Player]: typeof(ProfileStore:LoadProfileAsync("")) } = {}

local PlayerDataService = {}

function PlayerDataService.getProfile(player: Player)
    return Profiles[player]
end

function PlayerDataService.start()
    local function onPlayerAdded(player: Player)
        -- Session locking happens automatically inside LoadProfileAsync.
        -- If another server holds the lock, this yields until it releases.
        local profile = ProfileStore:LoadProfileAsync(
            "Player_" .. player.UserId,
            "ForceLoad" -- Steal the lock if the other server is unresponsive
        )

        if profile == nil then
            -- Profile could not be loaded (DataStore outage, etc.)
            player:Kick("Unable to load your data. Please rejoin.")
            return
        end

        -- Guard: player may have left while we were loading
        if not player:IsDescendantOf(Players) then
            profile:Release()
            return
        end

        -- If the profile is released (session stolen by another server), kick
        profile:ListenToRelease(function()
            Profiles[player] = nil
            player:Kick("Your data was loaded on another server. Please rejoin.")
        end)

        Profiles[player] = profile
    end

    local function onPlayerRemoving(player: Player)
        local profile = Profiles[player]
        if profile then
            profile:Release() -- Releases session lock AND saves
            Profiles[player] = nil
        end
    end

    Players.PlayerAdded:Connect(onPlayerAdded)
    Players.PlayerRemoving:Connect(onPlayerRemoving)

    -- Handle players already in game (studio edge case)
    for _, player in Players:GetPlayers() do
        task.spawn(onPlayerAdded, player)
    end
end

return PlayerDataService
```

---

## SE-2 | Critical | Client-Side Currency Manipulation

### Description

Any value stored on or transmitted to the client can be read and modified by exploiters.
If your game stores currency in a `NumberValue` inside the player's character, a
`leaderstats` IntValue, or sends the balance via a RemoteEvent for the client to "hold,"
an exploiter can set that value to anything they want. The server then trusts it.

This is the single most common exploit in Roblox games.

### Symptoms

- Players with impossibly high currency (999,999,999 coins after playing for 2 minutes).
- Economy collapse — items that should be rare are owned by everyone.
- Leaderboard entries with absurd values.
- Reports of "hackers" in your game from legitimate players.

### Solution

Currency and all authoritative game state **must live exclusively on the server.** The
client should only receive read-only display values. Never accept currency amounts from
the client. Never let the client tell the server "set my coins to X." Instead, the server
computes all transactions internally and pushes the result to the client for display only.

### Code Example

```luau
-- ServerScriptService/CurrencyService.luau
-- All currency logic is server-authoritative. The client NEVER sends a balance.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PlayerDataService = require(script.Parent.PlayerDataService)

-- Remote used ONLY to push display updates to the client
local CurrencyChanged = ReplicatedStorage.Remotes.CurrencyChanged :: RemoteEvent

local CurrencyService = {}

-- Server-only: Add currency. Called by server systems (quests, shops, etc.)
function CurrencyService.addCoins(player: Player, amount: number): boolean
    assert(typeof(amount) == "number", "Amount must be a number")
    assert(amount > 0, "Amount must be positive")
    assert(amount == math.floor(amount), "Amount must be an integer")
    assert(amount <= 1_000_000, "Amount exceeds single-transaction limit")

    local profile = PlayerDataService.getProfile(player)
    if not profile then
        return false
    end

    profile.Data.Coins += amount

    -- Push display update to client (client cannot modify this)
    CurrencyChanged:FireClient(player, "Coins", profile.Data.Coins)
    return true
end

-- Server-only: Spend currency. Returns true if successful, false if insufficient.
function CurrencyService.spendCoins(player: Player, amount: number): boolean
    assert(typeof(amount) == "number", "Amount must be a number")
    assert(amount > 0, "Amount must be positive")
    assert(amount == math.floor(amount), "Amount must be an integer")

    local profile = PlayerDataService.getProfile(player)
    if not profile then
        return false
    end

    if profile.Data.Coins < amount then
        return false -- Insufficient funds
    end

    profile.Data.Coins -= amount
    CurrencyChanged:FireClient(player, "Coins", profile.Data.Coins)
    return true
end

function CurrencyService.getCoins(player: Player): number
    local profile = PlayerDataService.getProfile(player)
    return if profile then profile.Data.Coins else 0
end

return CurrencyService
```

```luau
-- StarterPlayerScripts/CurrencyDisplay.client.luau
-- Client ONLY listens for display updates. It never sends currency data.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Players = game:GetService("Players")

local CurrencyChanged = ReplicatedStorage.Remotes.CurrencyChanged :: RemoteEvent

local localPlayer = Players.LocalPlayer
local playerGui = localPlayer:WaitForChild("PlayerGui")

CurrencyChanged.OnClientEvent:Connect(function(currencyName: string, newValue: number)
    -- Update UI display only
    local label = playerGui:FindFirstChild(currencyName .. "Label", true)
    if label and label:IsA("TextLabel") then
        label.Text = tostring(newValue)
    end
end)
```

---

## SE-3 | Critical | ProcessReceipt Mishandling

### Description

`MarketplaceService.ProcessReceipt` is the callback Roblox calls when a player completes a
developer product purchase. If you do not return `Enum.ProductPurchaseDecision.PurchaseGranted`,
Roblox will **retry the callback** on every server the player joins — potentially granting
the item multiple times. If you return `PurchaseGranted` *before* actually granting the item
and the grant fails, the player loses their Robux with nothing to show for it.

This is real-money revenue at stake.

### Symptoms

- Players receive duplicate items from a single purchase.
- Players are charged but never receive their item (Roblox thinks it was granted).
- Purchase receipts pile up and spam the callback on every join.
- Customer support tickets about missing purchases.

### Solution

1. Check if the purchase was already recorded (idempotency).
2. **Grant the item/currency first.**
3. **Save the grant to the DataStore.**
4. Only THEN return `PurchaseGranted`.
5. If anything fails, return `NotProcessedYet` so Roblox retries later.

### Code Example

```luau
-- ServerScriptService/GamepassAndProductHandler.luau

local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local PlayerDataService = require(script.Parent.PlayerDataService)
local CurrencyService = require(script.Parent.CurrencyService)

local PRODUCTS = {
    [123456789] = {
        name = "100 Coins",
        grant = function(player: Player): boolean
            return CurrencyService.addCoins(player, 100)
        end,
    },
    [987654321] = {
        name = "500 Coins",
        grant = function(player: Player): boolean
            return CurrencyService.addCoins(player, 500)
        end,
    },
}

local function processReceipt(
    receiptInfo: {
        PlayerId: number,
        ProductId: number,
        PurchaseId: string,
        CurrencySpent: number,
        PlaceIdWherePurchased: number,
    }
): Enum.ProductPurchaseDecision

    -- 1. Find the player in the server
    local player = Players:GetPlayerByUserId(receiptInfo.PlayerId)
    if not player then
        -- Player left; return NotProcessedYet so Roblox retries when they rejoin
        return Enum.ProductPurchaseDecision.NotProcessedYet
    end

    -- 2. Wait for their profile to load
    local profile = PlayerDataService.getProfile(player)
    if not profile then
        return Enum.ProductPurchaseDecision.NotProcessedYet
    end

    -- 3. Check idempotency — was this PurchaseId already granted?
    if table.find(profile.Data.ProcessedReceipts, receiptInfo.PurchaseId) then
        -- Already granted; tell Roblox to stop retrying
        return Enum.ProductPurchaseDecision.PurchaseGranted
    end

    -- 4. Look up and execute the grant
    local productConfig = PRODUCTS[receiptInfo.ProductId]
    if not productConfig then
        warn("[ProcessReceipt] Unknown ProductId:", receiptInfo.ProductId)
        return Enum.ProductPurchaseDecision.NotProcessedYet
    end

    local grantSuccess = productConfig.grant(player)
    if not grantSuccess then
        -- Grant failed (maybe profile released mid-grant); retry later
        return Enum.ProductPurchaseDecision.NotProcessedYet
    end

    -- 5. Record the PurchaseId so we never double-grant
    table.insert(profile.Data.ProcessedReceipts, receiptInfo.PurchaseId)

    -- Keep the receipts list from growing forever (keep last 100)
    if #profile.Data.ProcessedReceipts > 100 then
        table.remove(profile.Data.ProcessedReceipts, 1)
    end

    -- 6. ONLY NOW tell Roblox the purchase is complete
    return Enum.ProductPurchaseDecision.PurchaseGranted
end

MarketplaceService.ProcessReceipt = processReceipt
```

---
