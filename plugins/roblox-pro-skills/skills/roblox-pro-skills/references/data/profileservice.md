<!-- origin: legacy-lessons -->
# Data: Profile Libraries (ProfileService / ProfileStore)

> Session-locking theory and library usage for player-data profiles.
> Verify against current docs before relying on details.

## ProfileService vs ProfileStore — check maintenance first

Two related libraries; do not recommend one blindly:

- **ProfileService** (MadStudio) — the older community standard. Upstream repo is largely inactive;
  the examples below still describe its API correctly.
- **ProfileStore** (loleris / MadStudioRoblox) — the maintained successor: same session-locking
  concepts, updated API (`ProfileStore.New(name, template)`, `LoadProfileAsync`,
  `ListenToRelease`, `Release`), faster lock resolution via MessagingService. Default recommendation
  for new projects (see `references/architecture/ecosystem.md`).

Before recommending either in a real project: check the repo's last-commit date and issues, and say
what you found. "Maintenance state verified" is part of the data-safety rig
(`references/rigs/cost-and-data-safety.md`), not a nice-to-have.

## Session locking (applies to both)

The concept both libraries implement, and the thing you must get right even hand-rolling:
[see "Session Locking Explained" below](#session-locking-explained).

### Why Use It

| Feature | Raw DataStore | ProfileService / ProfileStore |
|---------|--------------|-------------------------------|
| Session locking | Manual (hard) | Automatic |
| Auto-save | Manual | Built-in |
| Schema migration | Manual | Supported |
| Data corruption protection | None | Built-in |
| Retry logic | Manual | Built-in |
| BindToClose handling | Manual | Automatic |

### Installation

**With Wally:**

```toml
# wally.toml — ProfileService (older; check maintenance before choosing)
[dependencies]
ProfileService = "madstudioroblox/profileservice@1.4.0"
# ProfileStore (successor, default recommendation for new projects):
# ProfileStore = "loleris/profilestore@1.0.x"  # pin the current version; check the repo
```

Run `wally install`, then require from the Packages folder.

**Manual:** Download from GitHub and place the ModuleScript into ServerScriptService or ReplicatedStorage.

### Complete ProfileService Setup (API shown as documented by upstream; if you choose ProfileStore, adapt the calls to its API)

```luau
-- ServerScript in ServerScriptService
local Players = game:GetService("Players")
local ServerScriptService = game:GetService("ServerScriptService")

local ProfileService = require(ServerScriptService.Packages.ProfileService)
-- Adjust the require path based on where you installed it

-- Define the profile template (default data for new players)
local PROFILE_TEMPLATE = {
    DataVersion = 1,
    Cash = 0,
    Level = 1,
    Experience = 0,
    Inventory = {},
    Settings = {
        MusicVolume = 0.5,
        SFXVolume = 0.8,
    },
    Statistics = {
        TotalPlayTime = 0,
        GamesPlayed = 0,
    },
}

-- Create the ProfileStore (wraps a DataStore)
local ProfileStore = ProfileService.GetProfileStore("PlayerProfiles_v1", PROFILE_TEMPLATE)

-- Active profiles cache
local Profiles: { [Player]: typeof(ProfileStore:LoadProfileAsync("")) } = {}

local function onProfileLoaded(player: Player, profile)
    -- Session lock: if the profile was stolen by another server, release and kick
    profile:AddUserId(player.UserId) -- GDPR compliance
    profile:Reconcile() -- Fills in missing fields from PROFILE_TEMPLATE

    profile:ListenToRelease(function()
        Profiles[player] = nil
        player:Kick("Your data was loaded on another server. Please rejoin.")
    end)

    -- Check if player is still in game (they may have left during async load)
    if not player:IsDescendantOf(Players) then
        profile:Release()
        return
    end

    -- Store and set up the player
    Profiles[player] = profile

    -- Example: set up leaderstats from profile data
    local leaderstats = Instance.new("Folder")
    leaderstats.Name = "leaderstats"
    leaderstats.Parent = player

    local cash = Instance.new("IntValue")
    cash.Name = "Cash"
    cash.Value = profile.Data.Cash
    cash.Parent = leaderstats

    local level = Instance.new("IntValue")
    level.Name = "Level"
    level.Value = profile.Data.Level
    level.Parent = leaderstats
end

Players.PlayerAdded:Connect(function(player: Player)
    local profile = ProfileStore:LoadProfileAsync(
        "Player_" .. player.UserId,
        "ForceLoad" -- Wait until the session lock is acquired
    )

    if profile == nil then
        player:Kick("Unable to load your data. Please rejoin.")
        return
    end

    onProfileLoaded(player, profile)
end)

Players.PlayerRemoving:Connect(function(player: Player)
    local profile = Profiles[player]
    if profile then
        -- Sync leaderstats back to profile before release
        local leaderstats = player:FindFirstChild("leaderstats")
        if leaderstats then
            profile.Data.Cash = leaderstats.Cash.Value
            profile.Data.Level = leaderstats.Level.Value
        end

        profile:Release()
    end
end)

-- Helper to get a player's profile from other scripts
-- Export this via a ModuleScript in production
local function getProfile(player: Player)
    return Profiles[player]
end
```

### Accessing Profile Data From Other Scripts

```luau
-- In another ServerScript or ModuleScript
local function addCash(player: Player, amount: number)
    local profile = getProfile(player)
    if not profile then
        return
    end

    profile.Data.Cash += amount

    -- Also update leaderstats if visible
    local leaderstats = player:FindFirstChild("leaderstats")
    if leaderstats and leaderstats:FindFirstChild("Cash") then
        leaderstats.Cash.Value = profile.Data.Cash
    end
end
```

---

## Session Locking Explained

### The Problem

Without session locking, data corruption can occur during server hops:

```text
Timeline:
  t=0   Player is on Server A, data loaded
  t=1   Player teleports to Server B
  t=2   Server B starts loading player data from DataStore
  t=3   Server A fires PlayerRemoving, starts saving data
  t=4   Server B finishes loading (gets STALE data)
  t=5   Server A finishes saving (writes LATEST data)
  t=6   Server B eventually saves its stale copy, OVERWRITING the latest data

Result: Player loses progress from Server A session
```

### The Solution

Session locking ensures that only one server can own a player's data at a time:

```text
Timeline with Session Locking:
  t=0   Server A loads profile, acquires session lock
  t=1   Player teleports to Server B
  t=2   Server B tries to load -- sees lock owned by Server A, WAITS
  t=3   Server A fires PlayerRemoving, saves data, RELEASES lock
  t=4   Server B detects lock released, acquires lock, loads LATEST data

Result: No data loss
```

### How ProfileService Implements It

1. When `LoadProfileAsync` is called, ProfileService writes a session lock tag (server JobId) to the DataStore entry.
2. If another server already holds the lock, ProfileService either waits ("ForceLoad") or gives up ("Steal").
3. The locking server periodically refreshes the lock via auto-save.
4. On `profile:Release()`, the lock is cleared and the data is saved.
5. If a server crashes without releasing, the lock expires after a timeout (~30 minutes by default), and another server can then claim it.

**You do NOT need to implement session locking manually.** ProfileService handles all of this. This is the primary reason to use it over raw DataStoreService.

---
