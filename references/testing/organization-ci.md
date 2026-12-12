<!-- origin: legacy-lessons -->
# Testing: Organization Ci

> Test organization, CI, manual QA workflows, and a worked example.
> Verify against current docs before relying on details.

## Contents

- [Manual Testing Workflows](#manual-testing-workflows)
  - [Pre-Release Checklist](#pre-release-checklist)
  - [Studio Test Server (Multi-Player)](#studio-test-server-multi-player)
- [Test Organization](#test-organization)
  - [Rojo Project Structure (Recommended)](#rojo-project-structure-recommended)
  - [Studio-Only Structure](#studio-only-structure)
  - [Naming Conventions](#naming-conventions)
- [CI/CD Integration](#cicd-integration)
  - [Running Tests Headlessly with Lune](#running-tests-headlessly-with-lune)
  - [GitHub Actions Workflow](#github-actions-workflow)
  - [Aftman Tool Versions (`aftman.toml`)](#aftman-tool-versions-aftmantoml)
- [Best Practices](#best-practices)
  - [Test Critical Paths First](#test-critical-paths-first)
  - [General Guidelines](#general-guidelines)
- [Anti-Patterns](#anti-patterns)
  - [Testing Only Manually in Studio](#testing-only-manually-in-studio)
  - [No Tests for Monetization Code](#no-tests-for-monetization-code)
  - [Untestable Tightly-Coupled Modules](#untestable-tightly-coupled-modules)
  - [Tests That Depend on Execution Order](#tests-that-depend-on-execution-order)
  - [Ignoring Flaky Tests](#ignoring-flaky-tests)
- [Full Example: CurrencyManager with Tests](#full-example-currencymanager-with-tests)
  - [Module (`CurrencyManager.luau`)](#module-currencymanagerluau)
  - [Test (`CurrencyManager.spec.luau`)](#test-currencymanagerspecluau)

---

## Manual Testing Workflows

Automated tests do not cover everything. Use this checklist for manual playtesting:

### Pre-Release Checklist

- [ ] **Mobile playtest** — Touch controls work, UI fits small screens, no overlapping buttons
- [ ] **Multi-player test** (Studio local server, 2+ players) — Replication works, no desync, RemoteEvents fire correctly
- [ ] **Edge cases**:
  - Disconnect mid-save (does data persist or rollback cleanly?)
  - Rejoin immediately after leaving
  - Rapid-fire actions (spam click buy button, spam attack)
  - Inventory at max capacity
- [ ] **Monetization flow**:
  - Game pass ownership detection works
  - Developer product purchase prompt appears
  - Receipt processing completes and grants items
  - Duplicate receipt handling (idempotent processing)
- [ ] **First-time user experience** — New player gets default data, tutorial triggers, no errors in output
- [ ] **Performance** — MicroProfiler shows no frame spikes on spawn, no memory leaks during extended play

### Studio Test Server (Multi-Player)

1. File -> Test -> Start (set player count to 2+)
2. Each client window is a separate player instance
3. Server window shows server-side output
4. Verify: leaderboards update for both, chat works, interactions replicate

---

## Test Organization

### Rojo Project Structure (Recommended)

```text
project/
  src/
    server/
      DataManager.luau
      InventoryManager.luau
      CurrencyManager.luau
    shared/
      DamageCalc.luau
      Utils.luau
    client/
      UIController.luau
  tests/
    server/
      DataManager.spec.luau
      InventoryManager.spec.luau
      CurrencyManager.spec.luau
    shared/
      DamageCalc.spec.luau
      Utils.spec.luau
    mocks/
      MockDataStoreService.luau
      MockPlayers.luau
      MockSignal.luau
      MockRemoteEvent.luau
    init.spec.luau            -- test runner entry
  wally.toml
  default.project.json
```

### Studio-Only Structure

```text
ServerScriptService/
  Tests/
    TestRunner (Script)
    Specs/
      CurrencyManager.spec
      DamageCalc.spec
    Mocks/
      MockDataStoreService
      MockPlayers
```

### Naming Conventions

| Convention | Example |
|---|---|
| Spec file suffix | `CurrencyManager.spec.luau` |
| Mock file prefix | `MockDataStoreService.luau` |
| Describe block | `describe("CurrencyManager")` |
| Test name | `it("should deduct gold on purchase")` |

---

## CI/CD Integration

### Running Tests Headlessly with Lune

[Lune](https://lune-org.github.io/docs) is a standalone Luau runtime that can execute TestEZ specs outside of Roblox Studio.

Create a test runner script (`run-tests.luau`):

```luau
local process = require("@lune/process")
local fs = require("@lune/fs")

-- Require TestEZ (bundled or installed via pesde/wally for lune)
local TestEZ = require("./DevPackages/TestEZ")

-- Point TestEZ at your spec files
local results = TestEZ.TestBootstrap:run({
    -- List directories containing .spec.luau files
    "./tests/server",
    "./tests/shared",
})

if results.failureCount > 0 then
    process.exit(1)
end
```

### GitHub Actions Workflow

```yaml
name: Roblox CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  lint-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Aftman (toolchain manager)
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Install Wally packages
        run: wally install

      - name: Selene lint
        run: selene src/ tests/

      - name: StyLua format check
        run: stylua --check src/ tests/

      - name: Run TestEZ tests via Lune
        run: lune run run-tests.luau

      - name: Build Roblox place file
        run: rojo build default.project.json -o game.rbxl
```

### Aftman Tool Versions (`aftman.toml`)

```toml
[tools]
rojo = "rojo-rbx/rojo@7.4.4"
wally = "UpliftGames/wally@0.3.2"
selene = "Kampfkarren/selene@0.27.1"
stylua = "JohnnyMorganz/StyLua@0.20.0"
lune = "lune-org/lune@0.8.9"
```

---

## Best Practices

### Test Critical Paths First

Prioritize tests for code where bugs cost the most:

1. **Data save/load** — A bug here can wipe player progress. Test serialization, deserialization, migration, and edge cases (empty data, corrupt data).
2. **Purchases and monetization** — Receipt processing must be idempotent. Test duplicate receipts, test granting after purchase, test failure recovery.
3. **Combat damage / core gameplay math** — Players notice immediately when damage numbers are wrong. Test crit, armor, buffs, edge values.
4. **Server-side validation** — Every RemoteEvent handler that accepts client input must validate. Test with out-of-range values, wrong types, and nil.

### General Guidelines

- **Keep tests fast.** Each test should run in milliseconds. If a test needs `task.wait()`, you are likely testing integration-level behavior — separate it from unit tests.
- **One assertion focus per test.** A test named `"should add gold"` should test adding gold, not also test removing gold and checking the balance format.
- **Test server-side validation independently.** Do not rely on the client sending correct data. Write tests that call server validation functions with malicious inputs.
- **Write a test before fixing a bug.** Reproduce the bug in a failing test first, then fix the code until the test passes. This prevents regressions.
- **Use deterministic data.** Avoid `math.random()` in tests. Use fixed seed values or hardcoded inputs so failures are reproducible.
- **Reset state in `beforeEach`.** Never let one test depend on the side effects of another.

---

## Anti-Patterns

### Testing Only Manually in Studio

**Problem:** You click around in Studio, it seems to work, you ship. A week later an edge case surfaces in production.

**Fix:** Write automated tests for core logic. Manual playtesting supplements automated tests; it does not replace them.

### No Tests for Monetization Code

**Problem:** Receipt processing is written once, never tested, and breaks silently. Players pay real money and receive nothing.

**Fix:** Unit test `processReceipt` with mock MarketplaceService. Test duplicate receipts, test every product ID, test failure paths.

### Untestable Tightly-Coupled Modules

**Problem:**

```luau
-- Everything is hardcoded; impossible to test without a live game
function Module.onPlayerJoin()
    local player = game.Players.LocalPlayer
    local data = game:GetService("DataStoreService"):GetDataStore("Main"):GetAsync(player.UserId)
    local gui = player.PlayerGui:WaitForChild("MainUI")
    gui.GoldLabel.Text = tostring(data.gold)
end
```

**Fix:** Break it apart. Pure logic in one module, engine glue in another. Inject services.

```luau
-- Pure logic (testable)
function CurrencyFormatter.formatGold(gold: number): string
    return tostring(gold)
end

-- Glue code (thin, not unit tested, covered by integration/manual tests)
function UIController.updateGoldDisplay(player, gold)
    local gui = player.PlayerGui:WaitForChild("MainUI")
    gui.GoldLabel.Text = CurrencyFormatter.formatGold(gold)
end
```

### Tests That Depend on Execution Order

**Problem:** Test B passes only if Test A runs first because A sets up shared state.

**Fix:** Use `beforeEach` to create fresh state for every test. Each test must be independently runnable.

### Ignoring Flaky Tests

**Problem:** A test sometimes passes and sometimes fails. The team marks it as "known flaky" and ignores it.

**Fix:** Flaky tests usually indicate shared mutable state, timing issues, or race conditions. Fix the root cause or delete the test — a flaky test is worse than no test because it erodes trust in the suite.

---

## Full Example: CurrencyManager with Tests

### Module (`CurrencyManager.luau`)

```luau
local CurrencyManager = {}
CurrencyManager.__index = CurrencyManager

export type CurrencyData = {
    gold: number,
    gems: number,
}

function CurrencyManager.new(dataStoreService)
    local self = setmetatable({}, CurrencyManager)
    self._store = dataStoreService:GetDataStore("Currency")
    self._cache = {} :: { [number]: CurrencyData }
    return self
end

function CurrencyManager.newPlayerData(): CurrencyData
    return {
        gold = 0,
        gems = 0,
    }
end

function CurrencyManager:loadPlayer(playerId: number): CurrencyData
    local raw = self._store:GetAsync("currency_" .. tostring(playerId))
    local data = raw or CurrencyManager.newPlayerData()
    self._cache[playerId] = data
    return data
end

function CurrencyManager:savePlayer(playerId: number)
    local data = self._cache[playerId]
    if data then
        self._store:SetAsync("currency_" .. tostring(playerId), data)
    end
end

function CurrencyManager:getGold(playerId: number): number
    local data = self._cache[playerId]
    return if data then data.gold else 0
end

function CurrencyManager:addGold(playerId: number, amount: number): boolean
    if amount <= 0 then
        return false
    end
    local data = self._cache[playerId]
    if not data then
        return false
    end
    data.gold += amount
    return true
end

function CurrencyManager:removeGold(playerId: number, amount: number): boolean
    if amount <= 0 then
        return false
    end
    local data = self._cache[playerId]
    if not data then
        return false
    end
    if data.gold < amount then
        return false -- insufficient funds
    end
    data.gold -= amount
    return true
end

function CurrencyManager:transferGold(fromId: number, toId: number, amount: number): boolean
    if not self:removeGold(fromId, amount) then
        return false
    end
    if not self:addGold(toId, amount) then
        -- Rollback
        self:addGold(fromId, amount)
        return false
    end
    return true
end

return CurrencyManager
```

### Test (`CurrencyManager.spec.luau`)

```luau
return function()
    local MockDataStoreService = require(script.Parent.Parent.Mocks.MockDataStoreService)
    local CurrencyManager = require(script.Parent.CurrencyManager)

    describe("CurrencyManager", function()
        local mockDSS
        local manager

        beforeEach(function()
            mockDSS = MockDataStoreService.new()
            manager = CurrencyManager.new(mockDSS)
        end)

        describe("newPlayerData", function()
            it("should return zero gold and zero gems", function()
                local data = CurrencyManager.newPlayerData()
                expect(data.gold).to.equal(0)
                expect(data.gems).to.equal(0)
            end)
        end)

        describe("loadPlayer", function()
            it("should return default data for a new player", function()
                local data = manager:loadPlayer(1001)
                expect(data.gold).to.equal(0)
                expect(data.gems).to.equal(0)
            end)

            it("should return saved data for an existing player", function()
                -- Pre-populate the mock store
                local store = mockDSS:GetDataStore("Currency")
                store:SetAsync("currency_1001", { gold = 500, gems = 10 })

                local data = manager:loadPlayer(1001)
                expect(data.gold).to.equal(500)
                expect(data.gems).to.equal(10)
            end)
        end)

        describe("savePlayer", function()
            it("should persist data to the store", function()
                manager:loadPlayer(1001)
                manager:addGold(1001, 250)
                manager:savePlayer(1001)

                -- Verify by reading directly from the mock store
                local store = mockDSS:GetDataStore("Currency")
                local raw = store:GetAsync("currency_1001")
                expect(raw.gold).to.equal(250)
            end)

            it("should do nothing for an unloaded player", function()
                -- Should not error
                manager:savePlayer(9999)
            end)
        end)

        describe("addGold", function()
            it("should increase gold by the given amount", function()
                manager:loadPlayer(1001)
                local ok = manager:addGold(1001, 100)
                expect(ok).to.equal(true)
                expect(manager:getGold(1001)).to.equal(100)
            end)

            it("should accumulate across multiple calls", function()
                manager:loadPlayer(1001)
                manager:addGold(1001, 50)
                manager:addGold(1001, 75)
                expect(manager:getGold(1001)).to.equal(125)
            end)

            it("should reject zero amount", function()
                manager:loadPlayer(1001)
                local ok = manager:addGold(1001, 0)
                expect(ok).to.equal(false)
                expect(manager:getGold(1001)).to.equal(0)
            end)

            it("should reject negative amount", function()
                manager:loadPlayer(1001)
                local ok = manager:addGold(1001, -50)
                expect(ok).to.equal(false)
            end)

            it("should fail for unloaded player", function()
                local ok = manager:addGold(9999, 100)
                expect(ok).to.equal(false)
            end)
        end)

        describe("removeGold", function()
            it("should decrease gold by the given amount", function()
                manager:loadPlayer(1001)
                manager:addGold(1001, 200)
                local ok = manager:removeGold(1001, 50)
                expect(ok).to.equal(true)
                expect(manager:getGold(1001)).to.equal(150)
            end)

            it("should reject removal exceeding balance", function()
                manager:loadPlayer(1001)
                manager:addGold(1001, 30)
                local ok = manager:removeGold(1001, 50)
                expect(ok).to.equal(false)
                expect(manager:getGold(1001)).to.equal(30) -- unchanged
            end)

            it("should reject zero amount", function()
                manager:loadPlayer(1001)
                local ok = manager:removeGold(1001, 0)
                expect(ok).to.equal(false)
            end)

            it("should reject negative amount", function()
                manager:loadPlayer(1001)
                local ok = manager:removeGold(1001, -10)
                expect(ok).to.equal(false)
            end)
        end)

        describe("transferGold", function()
            it("should move gold from one player to another", function()
                manager:loadPlayer(1001)
                manager:loadPlayer(1002)
                manager:addGold(1001, 500)

                local ok = manager:transferGold(1001, 1002, 200)
                expect(ok).to.equal(true)
                expect(manager:getGold(1001)).to.equal(300)
                expect(manager:getGold(1002)).to.equal(200)
            end)

            it("should fail if sender has insufficient funds", function()
                manager:loadPlayer(1001)
                manager:loadPlayer(1002)
                manager:addGold(1001, 50)

                local ok = manager:transferGold(1001, 1002, 100)
                expect(ok).to.equal(false)
                expect(manager:getGold(1001)).to.equal(50)  -- unchanged
                expect(manager:getGold(1002)).to.equal(0)   -- unchanged
            end)

            it("should fail if recipient is not loaded", function()
                manager:loadPlayer(1001)
                manager:addGold(1001, 500)

                local ok = manager:transferGold(1001, 9999, 100)
                expect(ok).to.equal(false)
                expect(manager:getGold(1001)).to.equal(500) -- rollback
            end)
        end)

        describe("getGold", function()
            it("should return 0 for unloaded player", function()
                expect(manager:getGold(9999)).to.equal(0)
            end)
        end)
    end)
end
```
