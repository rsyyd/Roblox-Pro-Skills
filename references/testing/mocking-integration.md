<!-- origin: legacy-lessons -->
# Testing: Mocking Integration

> Mocking engine services, integration tests, and MCP-driven test runs.
> Verify against current docs before relying on details.

## Mocking Roblox Services

### Mock Players Service

```luau
local MockPlayers = {}
MockPlayers.__index = MockPlayers

function MockPlayers.new()
    local self = setmetatable({}, MockPlayers)
    self._players = {}
    self.PlayerAdded = MockSignal.new()
    self.PlayerRemoving = MockSignal.new()
    return self
end

function MockPlayers:GetPlayers()
    return self._players
end

function MockPlayers:addFakePlayer(mockPlayer)
    table.insert(self._players, mockPlayer)
    self.PlayerAdded:Fire(mockPlayer)
end

function MockPlayers:removeFakePlayer(mockPlayer)
    local idx = table.find(self._players, mockPlayer)
    if idx then
        table.remove(self._players, idx)
        self.PlayerRemoving:Fire(mockPlayer)
    end
end

return MockPlayers
```

### Mock Signal (for RBXScriptSignal-like behavior)

```luau
local MockSignal = {}
MockSignal.__index = MockSignal

function MockSignal.new()
    return setmetatable({ _connections = {} }, MockSignal)
end

function MockSignal:Connect(callback)
    table.insert(self._connections, callback)
    return {
        Disconnect = function(conn)
            local idx = table.find(self._connections, callback)
            if idx then
                table.remove(self._connections, idx)
            end
        end,
    }
end

function MockSignal:Fire(...)
    for _, cb in self._connections do
        task.spawn(cb, ...)
    end
end

return MockSignal
```

### Mock DataStoreService (In-Memory)

```luau
local MockDataStore = {}
MockDataStore.__index = MockDataStore

function MockDataStore.new()
    return setmetatable({ _data = {} }, MockDataStore)
end

function MockDataStore:GetAsync(key)
    return self._data[key]
end

function MockDataStore:SetAsync(key, value)
    self._data[key] = value
end

function MockDataStore:UpdateAsync(key, transformFunction)
    local old = self._data[key]
    self._data[key] = transformFunction(old)
end

function MockDataStore:RemoveAsync(key)
    self._data[key] = nil
end

-- ------------------------------------------------

local MockDataStoreService = {}
MockDataStoreService.__index = MockDataStoreService

function MockDataStoreService.new()
    return setmetatable({ _stores = {} }, MockDataStoreService)
end

function MockDataStoreService:GetDataStore(name)
    if not self._stores[name] then
        self._stores[name] = MockDataStore.new()
    end
    return self._stores[name]
end

return MockDataStoreService
```

### Mock MarketplaceService

```luau
local MockMarketplaceService = {}
MockMarketplaceService.__index = MockMarketplaceService

function MockMarketplaceService.new(ownedGamepasses: { [number]: boolean }?)
    local self = setmetatable({}, MockMarketplaceService)
    self._ownedPasses = ownedGamepasses or {}
    self.PromptGamePassPurchaseFinished = MockSignal.new()
    return self
end

function MockMarketplaceService:UserOwnsGamePassAsync(_userId, gamePassId)
    return self._ownedPasses[gamePassId] == true
end

return MockMarketplaceService
```

---

## Integration Testing

Integration tests verify that **multiple modules work together correctly** — data flows across boundaries and side effects happen as expected.

### Pattern: DataManager + InventoryManager

```luau
return function()
    local MockDataStoreService = require(script.Parent.Mocks.MockDataStoreService)
    local DataManager = require(script.Parent.DataManager)
    local InventoryManager = require(script.Parent.InventoryManager)

    describe("DataManager + InventoryManager integration", function()
        local mockDSS
        local dataMgr
        local invMgr

        beforeEach(function()
            mockDSS = MockDataStoreService.new()
            dataMgr = DataManager.new(mockDSS)
            invMgr = InventoryManager.new(mockDSS)
        end)

        it("should persist inventory through save/load cycle", function()
            local playerId = 12345
            local inventory = { Sword = 1, Shield = 2, Potion = 10 }

            invMgr:saveInventory(playerId, inventory)
            local loaded = invMgr:loadInventory(playerId)

            expect(loaded.Sword).to.equal(1)
            expect(loaded.Shield).to.equal(2)
            expect(loaded.Potion).to.equal(10)
        end)

        it("should return empty inventory for new player", function()
            local loaded = invMgr:loadInventory(99999)
            expect(next(loaded)).to.equal(nil)
        end)
    end)
end
```

### Testing RemoteEvent Flows

For end-to-end remote flows in a test environment, create mock remotes:

```luau
local MockRemoteEvent = {}
MockRemoteEvent.__index = MockRemoteEvent

function MockRemoteEvent.new()
    local self = setmetatable({}, MockRemoteEvent)
    self.OnServerEvent = MockSignal.new()
    self.OnClientEvent = MockSignal.new()
    return self
end

function MockRemoteEvent:FireServer(...)
    self.OnServerEvent:Fire(nil, ...) -- nil = fake player in test
end

function MockRemoteEvent:FireClient(_player, ...)
    self.OnClientEvent:Fire(...)
end

function MockRemoteEvent:FireAllClients(...)
    self.OnClientEvent:Fire(...)
end

return MockRemoteEvent
```

Usage in a test:

```luau
it("should process purchase request and respond", function()
    local remote = MockRemoteEvent.new()
    local responded = false

    -- Simulate server handler
    remote.OnServerEvent:Connect(function(_player, itemId)
        -- Server validates and responds
        local success = ShopManager:tryPurchase(itemId, playerData)
        remote:FireClient(nil, success, itemId)
    end)

    -- Capture client response
    remote.OnClientEvent:Connect(function(success, itemId)
        responded = true
        expect(success).to.equal(true)
        expect(itemId).to.equal("Sword")
    end)

    remote:FireServer("Sword")
    expect(responded).to.equal(true)
end)
```

---

## MCP-Powered Testing

When Roblox Studio MCP tools are available, use them for automated smoke testing without leaving your editor.

### Automated Smoke Test Workflow

```text
1. start_playtest()
   - Launches a local test server in Studio

2. wait 5-10 seconds for game initialization

3. get_playtest_output()
   - Captures Output window logs
   - Look for: errors, warnings, "Script timeout" messages

4. Analyze the output
   - Any red error lines?  -> investigate and fix
   - Module load failures? -> check requires and paths
   - DataStore errors?     -> check mock/fallback setup

5. stop_playtest()
   - Ends the session cleanly
```

### Iterative Debugging Loop with MCP

```text
REPEAT:
    1. Apply code fix
    2. start_playtest()
    3. get_playtest_output() — scan for the specific error you are fixing
    4. If error persists → stop_playtest(), refine fix, go to 1
    5. If error gone     → stop_playtest(), move on
```

### Checking for Specific Errors

After `get_playtest_output()`, filter for critical patterns:

- `"error"` or `"Error"` — runtime errors
- `"attempt to index nil"` — missing references
- `"Infinite yield possible"` — WaitForChild timeouts
- `"HTTP 429"` — DataStore throttling
- `"not a valid member"` — API misuse or renamed properties

---
