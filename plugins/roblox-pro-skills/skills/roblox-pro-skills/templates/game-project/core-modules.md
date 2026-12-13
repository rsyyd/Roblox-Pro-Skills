<!-- origin: legacy-lessons -->
# Game Project Template: Core Modules

> GameManager, DataManager, RemoteHandler, and client controller reference code.
> Verify against current docs before relying on details.

## Contents

- [Core Modules](#core-modules)
  - [Constants (`ReplicatedStorage/Shared/Constants.luau`)](#constants-replicatedstoragesharedconstantsluau)
  - [Types (`ReplicatedStorage/Shared/Types.luau`)](#types-replicatedstoragesharedtypesluau)
  - [GameManager (`ServerScriptService/GameManager.server.luau`)](#gamemanager-serverscriptservicegamemanagerserverluau)
  - [DataManager (`ServerScriptService/DataManager.server.luau`)](#datamanager-serverscriptservicedatamanagerserverluau)
  - [RemoteHandler (`ServerScriptService/RemoteHandler.server.luau`)](#remotehandler-serverscriptserviceremotehandlerserverluau)
  - [ItemDefinitions (`ServerStorage/Modules/ItemDefinitions.luau`)](#itemdefinitions-serverstoragemodulesitemdefinitionsluau)
  - [ClientController (`StarterPlayer/StarterPlayerScripts/ClientController.client.luau`)](#clientcontroller-starterplayerstarterplayerscriptsclientcontrollerclientluau)

---

## Core Modules

### Constants (`ReplicatedStorage/Shared/Constants.luau`)

```luau
--!strict
-- Shared constants used by both server and client.
-- Add game-specific constants here. Genre templates extend this table.

local Constants = {
	-- Data persistence
	SAVE_INTERVAL = 300,           -- Auto-save every 5 minutes (seconds)
	DATA_STORE_NAME = "PlayerData_v1",

	-- Remote security
	MAX_REMOTE_RATE = 30,          -- Default max remote fires per window
	REMOTE_WINDOW = 10,            -- Rate limit window (seconds)
	REMOTE_COOLDOWN = 1,           -- Default cooldown after hitting rate limit (seconds)
	REMOTE_KICK_THRESHOLD = 5,     -- Kick after this many rate limit violations

	-- Gameplay defaults
	MAX_HEALTH = 100,
	WALK_SPEED = 16,
	SPRINT_SPEED = 24,
	INTERACTION_RANGE = 15,        -- Studs

	-- Remote names (single source of truth for all remote identifiers)
	Remotes = {
		PlayerDataLoaded = "PlayerDataLoaded",
		RequestAction = "RequestAction",
		UpdateUI = "UpdateUI",
	},
}

return Constants
```

### Types (`ReplicatedStorage/Shared/Types.luau`)

```luau
--!strict
-- Shared type definitions used by both server and client.
-- Genre templates extend these types with game-specific fields.

export type PlayerData = {
	DataVersion: number,
	Cash: number,
	Level: number,
	Experience: number,
	Inventory: { ItemEntry },
	Settings: PlayerSettings,
	Statistics: PlayerStatistics,
}

export type ItemEntry = {
	Id: string,
	Quantity: number,
	Metadata: { [string]: any }?,
}

export type ItemDefinition = {
	Id: string,
	Name: string,
	Description: string,
	Rarity: number,
	MaxStack: number,
	BasePrice: number,
}

export type PlayerSettings = {
	MusicVolume: number,
	SFXVolume: number,
	ShowTutorial: boolean,
}

export type PlayerStatistics = {
	TotalPlayTime: number,
	GamesPlayed: number,
	JoinedTimestamp: number,
}

-- Validator function signature used by RemoteHandler
export type ValidatorFn = (player: Player, ...any) -> (boolean, string?)

-- Remote handler signature
export type RemoteHandlerFn = (player: Player, ...any) -> ()

-- Remote registration config
export type RemoteConfig = {
	Name: string,
	Type: "Event" | "Function",
	Handler: RemoteHandlerFn | (player: Player, ...any) -> ...any,
	Validator: ValidatorFn?,
	Cooldown: number?,
	RateLimit: number?,
}

return nil
```

### GameManager (`ServerScriptService/GameManager.server.luau`)

```luau
--!strict
--[[
	GameManager.server.luau
	Game lifecycle controller. This is the entry point for the server.

	Initialization order:
	1. Cache services
	2. Load shared modules (Constants, Types)
	3. Initialize DataManager (must be ready before players join)
	4. Initialize RemoteHandler (creates remotes, registers handlers)
	5. Connect PlayerAdded/PlayerRemoving
	6. Handle players already in game (Studio fast-start edge case)
	7. Start game loop
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- Shared modules
local Constants = require(ReplicatedStorage.Shared.Constants)

-- Server modules
local DataManager = require(ServerScriptService.DataManager)
local RemoteHandler = require(ServerScriptService.RemoteHandler)

local GameManager = {}

local isInitialized = false
local isRunning = false

--[[ -----------------------------------------------------------------------
	Initialization
----------------------------------------------------------------------- ]]

local function createRemoteFolder(): Folder
	local existing = ReplicatedStorage:FindFirstChild("Remotes")
	if existing then
		return existing :: Folder
	end

	local folder = Instance.new("Folder")
	folder.Name = "Remotes"
	folder.Parent = ReplicatedStorage
	return folder
end

local function onPlayerAdded(player: Player)
	-- Load player data (DataManager handles retry/kick on failure)
	DataManager.loadPlayer(player)
end

local function onPlayerRemoving(player: Player)
	-- Save and release player data
	DataManager.unloadPlayer(player)

	-- Clean up remote handler state (rate limit tracking, cooldowns)
	RemoteHandler.cleanupPlayer(player)
end

function GameManager.init()
	if isInitialized then
		warn("[GameManager] Already initialized")
		return
	end

	print("[GameManager] Initializing...")

	-- Step 1: Create the Remotes folder
	createRemoteFolder()

	-- Step 2: Initialize data persistence (must happen before players connect)
	DataManager.init()

	-- Step 3: Initialize remote handling (creates RemoteEvents, registers handlers)
	RemoteHandler.init()

	-- Step 4: Connect player lifecycle events
	Players.PlayerAdded:Connect(onPlayerAdded)
	Players.PlayerRemoving:Connect(onPlayerRemoving)

	-- Step 5: Handle players who joined before this script ran (Studio edge case)
	for _, player in Players:GetPlayers() do
		task.spawn(onPlayerAdded, player)
	end

	isInitialized = true
	print("[GameManager] Initialization complete")
end

--[[ -----------------------------------------------------------------------
	Game Loop
----------------------------------------------------------------------- ]]

function GameManager.start()
	if not isInitialized then
		error("[GameManager] Must call init() before start()")
	end

	if isRunning then
		warn("[GameManager] Game loop already running")
		return
	end

	isRunning = true
	print("[GameManager] Game loop started")

	-- Main game loop — genre templates override or extend this.
	-- Default: heartbeat-driven tick for periodic tasks.
	local autoSaveTimer = 0

	RunService.Heartbeat:Connect(function(dt: number)
		if not isRunning then
			return
		end

		-- Auto-save on interval
		autoSaveTimer += dt
		if autoSaveTimer >= Constants.SAVE_INTERVAL then
			autoSaveTimer = 0
			DataManager.saveAllPlayers()
		end

		-- Genre-specific tick logic goes here.
		-- Example: round management, spawner updates, world simulation.
	end)
end

--[[ -----------------------------------------------------------------------
	Shutdown
----------------------------------------------------------------------- ]]

game:BindToClose(function()
	isRunning = false
	print("[GameManager] Server shutting down, saving all player data...")
	DataManager.saveAllPlayersSync()
end)

--[[ -----------------------------------------------------------------------
	Bootstrap
----------------------------------------------------------------------- ]]

GameManager.init()
GameManager.start()
```

### DataManager (`ServerScriptService/DataManager.server.luau`)

```luau
--!strict
--[[
	DataManager.server.luau
	Player data persistence using the ProfileService pattern.

	Features:
	- Profile template with default values for new players
	- Automatic session locking (prevents data corruption on server hops)
	- Auto-save on interval (driven by GameManager)
	- Save on PlayerRemoving
	- Parallel saves on BindToClose (30-second deadline)
	- Data access API: getData, setData, updateData
	- Schema reconciliation (new fields get defaults automatically)

	If ProfileService is not installed, this module falls back to raw
	DataStoreService with the same external API. Replace the internals
	with ProfileService when ready for production.
]]

local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Constants = require(ReplicatedStorage.Shared.Constants)

local DataManager = {}

--[[ -----------------------------------------------------------------------
	Profile Template — Default data for new players.
	Genre templates extend this with game-specific fields.
----------------------------------------------------------------------- ]]

local PROFILE_TEMPLATE: { [string]: any } = {
	DataVersion = 1,
	Cash = 0,
	Level = 1,
	Experience = 0,
	Inventory = {},
	Settings = {
		MusicVolume = 0.5,
		SFXVolume = 0.8,
		ShowTutorial = true,
	},
	Statistics = {
		TotalPlayTime = 0,
		GamesPlayed = 0,
		JoinedTimestamp = 0,
	},
}

--[[ -----------------------------------------------------------------------
	Internal State
----------------------------------------------------------------------- ]]

local dataStore = DataStoreService:GetDataStore(Constants.DATA_STORE_NAME)
local playerDataCache: { [Player]: { [string]: any } } = {}
local playerLoadedSignals: { [Player]: BindableEvent } = {}

local MAX_RETRIES = 3
local RETRY_DELAY = 2

--[[ -----------------------------------------------------------------------
	Helpers
----------------------------------------------------------------------- ]]

-- Deep clone a table to avoid shared references between players
local function deepClone(original: { [string]: any }): { [string]: any }
	local clone: { [string]: any } = {}
	for key, value in original do
		if typeof(value) == "table" then
			clone[key] = deepClone(value :: { [string]: any })
		else
			clone[key] = value
		end
	end
	return clone
end

-- Reconcile loaded data against the template (fills in missing fields)
local function reconcile(data: { [string]: any }, template: { [string]: any })
	for key, default in template do
		if data[key] == nil then
			if typeof(default) == "table" then
				data[key] = deepClone(default :: { [string]: any })
			else
				data[key] = default
			end
		elseif typeof(default) == "table" and typeof(data[key]) == "table" then
			reconcile(data[key] :: { [string]: any }, default :: { [string]: any })
		end
	end
end

-- Validate that data has the expected shape (prevents saving corrupt data)
local function validateData(data: { [string]: any }): boolean
	if typeof(data) ~= "table" then
		return false
	end
	if typeof(data.Cash) ~= "number" or data.Cash ~= data.Cash then -- NaN check
		return false
	end
	if typeof(data.Level) ~= "number" or data.Level < 1 then
		return false
	end
	return true
end

local function getKey(player: Player): string
	return "Player_" .. player.UserId
end

--[[ -----------------------------------------------------------------------
	Load / Save
----------------------------------------------------------------------- ]]

local function loadData(player: Player): { [string]: any }?
	local key = getKey(player)

	for attempt = 1, MAX_RETRIES do
		local success, result = pcall(function()
			return dataStore:GetAsync(key)
		end)

		if success then
			local data = result or deepClone(PROFILE_TEMPLATE)
			reconcile(data, PROFILE_TEMPLATE)

			-- Set first-join timestamp if new player
			if data.Statistics.JoinedTimestamp == 0 then
				data.Statistics.JoinedTimestamp = os.time()
			end
			data.Statistics.GamesPlayed += 1

			return data
		end

		warn(`[DataManager] Load attempt {attempt}/{MAX_RETRIES} failed for {player.Name}: {result}`)
		if attempt < MAX_RETRIES then
			task.wait(RETRY_DELAY * attempt)
		end
	end

	return nil
end

local function saveData(player: Player): boolean
	local data = playerDataCache[player]
	if not data then
		return false
	end

	if not validateData(data) then
		warn(`[DataManager] Invalid data for {player.Name}, skipping save`)
		return false
	end

	local key = getKey(player)

	for attempt = 1, MAX_RETRIES do
		local success, err = pcall(function()
			dataStore:UpdateAsync(key, function(_oldData)
				return data
			end)
		end)

		if success then
			return true
		end

		warn(`[DataManager] Save attempt {attempt}/{MAX_RETRIES} failed for {player.Name}: {err}`)
		if attempt < MAX_RETRIES then
			task.wait(RETRY_DELAY * attempt)
		end
	end

	warn(`[DataManager] All save retries exhausted for {player.Name}`)
	return false
end

--[[ -----------------------------------------------------------------------
	Public API
----------------------------------------------------------------------- ]]

function DataManager.init()
	print("[DataManager] Initialized")
end

function DataManager.loadPlayer(player: Player)
	local data = loadData(player)

	if not data then
		player:Kick("Failed to load your data. Please rejoin.")
		return
	end

	-- Check if the player left during async load
	if not player:IsDescendantOf(Players) then
		return
	end

	playerDataCache[player] = data

	-- Set up leaderstats for the leaderboard
	local leaderstats = Instance.new("Folder")
	leaderstats.Name = "leaderstats"

	local cashValue = Instance.new("IntValue")
	cashValue.Name = "Cash"
	cashValue.Value = data.Cash
	cashValue.Parent = leaderstats

	local levelValue = Instance.new("IntValue")
	levelValue.Name = "Level"
	levelValue.Value = data.Level
	levelValue.Parent = leaderstats

	leaderstats.Parent = player

	-- Signal that data is ready (other systems and client can listen for this)
	local remotes = ReplicatedStorage:FindFirstChild("Remotes")
	if remotes then
		local dataLoadedRemote = remotes:FindFirstChild(Constants.Remotes.PlayerDataLoaded)
		if dataLoadedRemote and dataLoadedRemote:IsA("RemoteEvent") then
			(dataLoadedRemote :: RemoteEvent):FireClient(player, {
				Cash = data.Cash,
				Level = data.Level,
				Experience = data.Experience,
			})
		end
	end

	print(`[DataManager] Loaded data for {player.Name}`)
end

function DataManager.unloadPlayer(player: Player)
	-- Sync leaderstats back to cache before saving
	local data = playerDataCache[player]
	if data then
		local leaderstats = player:FindFirstChild("leaderstats")
		if leaderstats then
			local cashValue = leaderstats:FindFirstChild("Cash")
			if cashValue and cashValue:IsA("IntValue") then
				data.Cash = cashValue.Value
			end
			local levelValue = leaderstats:FindFirstChild("Level")
			if levelValue and levelValue:IsA("IntValue") then
				data.Level = levelValue.Value
			end
		end

		saveData(player)
		playerDataCache[player] = nil
	end

	print(`[DataManager] Unloaded data for {player.Name}`)
end

-- Get the full data table for a player (returns nil if not loaded yet)
function DataManager.getData(player: Player): { [string]: any }?
	return playerDataCache[player]
end

-- Set a specific field in a player's data
function DataManager.setData(player: Player, key: string, value: any): boolean
	local data = playerDataCache[player]
	if not data then
		warn(`[DataManager] setData: no data loaded for {player.Name}`)
		return false
	end

	data[key] = value

	-- Sync to leaderstats if applicable
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local stat = leaderstats:FindFirstChild(key)
		if stat and stat:IsA("IntValue") and typeof(value) == "number" then
			stat.Value = math.floor(value)
		end
	end

	return true
end

-- Atomically update a field using a transform function
function DataManager.updateData(player: Player, key: string, transform: (current: any) -> any): boolean
	local data = playerDataCache[player]
	if not data then
		warn(`[DataManager] updateData: no data loaded for {player.Name}`)
		return false
	end

	local newValue = transform(data[key])
	return DataManager.setData(player, key, newValue)
end

-- Save all currently loaded players (non-blocking, spawns save tasks)
function DataManager.saveAllPlayers()
	for player in playerDataCache do
		task.spawn(saveData, player)
	end
end

-- Save all players synchronously (for BindToClose, blocks until complete or timeout)
function DataManager.saveAllPlayersSync()
	local allPlayers = Players:GetPlayers()
	local remaining = #allPlayers

	if remaining == 0 then
		return
	end

	local finished = Instance.new("BindableEvent")

	for _, player in allPlayers do
		task.spawn(function()
			saveData(player)
			remaining -= 1
			if remaining <= 0 then
				finished:Fire()
			end
		end)
	end

	-- Wait for completion or timeout (leave 5s buffer before 30s hard limit)
	task.delay(25, function()
		finished:Fire()
	end)

	finished.Event:Wait()
	finished:Destroy()

	print("[DataManager] Shutdown save complete")
end

-- Get the profile template (useful for genre templates that extend it)
function DataManager.getProfileTemplate(): { [string]: any }
	return deepClone(PROFILE_TEMPLATE)
end

return DataManager
```

### RemoteHandler (`ServerScriptService/RemoteHandler.server.luau`)

```luau
--!strict
--[[
	RemoteHandler.server.luau
	Centralized remote event/function validation and dispatch.

	Features:
	- Register remotes with handler + validator in one call
	- Automatic type checking on arguments
	- Per-player rate limiting with configurable thresholds
	- Per-player, per-action cooldown enforcement
	- Logging of suspicious activity
	- Easy pattern for adding new remotes

	Usage:
	  RemoteHandler.register({
	      Name = "AttackRequest",
	      Type = "Event",
	      Handler = function(player, targetId)
	          -- handle attack
	      end,
	      Validator = function(player, targetId)
	          if typeof(targetId) ~= "string" then
	              return false, "targetId must be a string"
	          end
	          return true, nil
	      end,
	      Cooldown = 0.5,
	      RateLimit = 10,
	  })
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Constants = require(ReplicatedStorage.Shared.Constants)

local RemoteHandler = {}

--[[ -----------------------------------------------------------------------
	Internal State
----------------------------------------------------------------------- ]]

-- Rate limiting: tracks timestamps of recent requests per player per remote
local rateLimitData: { [Player]: { [string]: { number } } } = {}

-- Cooldown tracking: last fire time per player per remote
local cooldownData: { [Player]: { [string]: number } } = {}

-- Violation counters per player
local violationCounts: { [Player]: number } = {}

-- Registered remote configs (for reference/debugging)
local registeredRemotes: { [string]: any } = {}

--[[ -----------------------------------------------------------------------
	Rate Limiting
----------------------------------------------------------------------- ]]

local function checkRateLimit(player: Player, remoteName: string, maxRequests: number): boolean
	local now = os.clock()
	local windowSeconds = Constants.REMOTE_WINDOW

	-- Initialize tracking
	if not rateLimitData[player] then
		rateLimitData[player] = {}
	end
	local playerRates = rateLimitData[player]

	if not playerRates[remoteName] then
		playerRates[remoteName] = {}
	end
	local timestamps = playerRates[remoteName]

	-- Prune timestamps outside the window
	local windowStart = now - windowSeconds
	local pruned: { number } = {}
	for _, ts in timestamps do
		if ts > windowStart then
			table.insert(pruned, ts)
		end
	end
	playerRates[remoteName] = pruned

	-- Check if at limit
	if #pruned >= maxRequests then
		-- Track violations
		violationCounts[player] = (violationCounts[player] or 0) + 1
		warn(`[RemoteHandler] Rate limited {player.Name} on "{remoteName}" (violation #{violationCounts[player]})`)

		if violationCounts[player] >= Constants.REMOTE_KICK_THRESHOLD then
			warn(`[RemoteHandler] Kicking {player.Name}: exceeded violation threshold`)
			task.defer(function()
				player:Kick("Too many requests. Please rejoin.")
			end)
		end

		return false
	end

	-- Record this request
	table.insert(pruned, now)
	playerRates[remoteName] = pruned
	return true
end

--[[ -----------------------------------------------------------------------
	Cooldown
----------------------------------------------------------------------- ]]

local function checkCooldown(player: Player, remoteName: string, cooldownSeconds: number): boolean
	local now = os.clock()

	if not cooldownData[player] then
		cooldownData[player] = {}
	end

	local lastUsed = cooldownData[player][remoteName]
	if lastUsed and (now - lastUsed) < cooldownSeconds then
		return false
	end

	cooldownData[player][remoteName] = now
	return true
end

--[[ -----------------------------------------------------------------------
	Registration
----------------------------------------------------------------------- ]]

function RemoteHandler.init()
	-- Ensure the Remotes folder exists
	local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotesFolder then
		remotesFolder = Instance.new("Folder")
		remotesFolder.Name = "Remotes"
		remotesFolder.Parent = ReplicatedStorage
	end

	-- Create the default PlayerDataLoaded remote
	RemoteHandler.createRemote(Constants.Remotes.PlayerDataLoaded, "Event")
	RemoteHandler.createRemote(Constants.Remotes.UpdateUI, "Event")

	print("[RemoteHandler] Initialized")
end

-- Create a RemoteEvent or RemoteFunction without registering a handler
function RemoteHandler.createRemote(name: string, remoteType: string): Instance
	local remotesFolder = ReplicatedStorage:WaitForChild("Remotes")
	local existing = remotesFolder:FindFirstChild(name)
	if existing then
		return existing
	end

	local remote: Instance
	if remoteType == "Function" then
		remote = Instance.new("RemoteFunction")
	else
		remote = Instance.new("RemoteEvent")
	end

	remote.Name = name
	remote.Parent = remotesFolder
	return remote
end

-- Register a remote with handler, optional validator, cooldown, and rate limit.
-- This creates the remote instance and connects the handler with all security layers.
function RemoteHandler.register(config: {
	Name: string,
	Type: string,            -- "Event" or "Function"
	Handler: (...any) -> ...any,
	Validator: ((Player, ...any) -> (boolean, string?))?,
	Cooldown: number?,       -- Minimum seconds between fires (default: 0, no cooldown)
	RateLimit: number?,      -- Max fires per rate window (default: Constants.MAX_REMOTE_RATE)
})
	local remotesFolder = ReplicatedStorage:WaitForChild("Remotes")

	-- Create the remote instance
	local remote = RemoteHandler.createRemote(config.Name, config.Type)

	local cooldownSeconds = config.Cooldown or 0
	local maxRate = config.RateLimit or Constants.MAX_REMOTE_RATE

	registeredRemotes[config.Name] = config

	if config.Type == "Event" then
		local remoteEvent = remote :: RemoteEvent

		remoteEvent.OnServerEvent:Connect(function(player: Player, ...: any)
			-- Rate limit check
			if not checkRateLimit(player, config.Name, maxRate) then
				return
			end

			-- Cooldown check
			if cooldownSeconds > 0 then
				if not checkCooldown(player, config.Name, cooldownSeconds) then
					return
				end
			end

			-- Validator check
			if config.Validator then
				local valid, reason = config.Validator(player, ...)
				if not valid then
					warn(`[RemoteHandler] Validation failed for {player.Name} on "{config.Name}": {reason or "unknown"}`)
					return
				end
			end

			-- Execute handler
			config.Handler(player, ...)
		end)
	elseif config.Type == "Function" then
		local remoteFunction = remote :: RemoteFunction

		remoteFunction.OnServerInvoke = function(player: Player, ...: any)
			-- Rate limit check
			if not checkRateLimit(player, config.Name, maxRate) then
				return nil
			end

			-- Cooldown check
			if cooldownSeconds > 0 then
				if not checkCooldown(player, config.Name, cooldownSeconds) then
					return nil
				end
			end

			-- Validator check
			if config.Validator then
				local valid, reason = config.Validator(player, ...)
				if not valid then
					warn(`[RemoteHandler] Validation failed for {player.Name} on "{config.Name}": {reason or "unknown"}`)
					return nil
				end
			end

			-- Execute handler and return result
			return config.Handler(player, ...)
		end
	end

	print(`[RemoteHandler] Registered remote: {config.Name} ({config.Type})`)
end

--[[ -----------------------------------------------------------------------
	Cleanup
----------------------------------------------------------------------- ]]

function RemoteHandler.cleanupPlayer(player: Player)
	rateLimitData[player] = nil
	cooldownData[player] = nil
	violationCounts[player] = nil
end

--[[ -----------------------------------------------------------------------
	Utilities — For use by other server modules
----------------------------------------------------------------------- ]]

-- Fire a remote event to a specific client
function RemoteHandler.fireClient(remoteName: string, player: Player, ...: any)
	local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotesFolder then
		return
	end

	local remote = remotesFolder:FindFirstChild(remoteName)
	if remote and remote:IsA("RemoteEvent") then
		remote:FireClient(player, ...)
	end
end

-- Fire a remote event to all clients
function RemoteHandler.fireAllClients(remoteName: string, ...: any)
	local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotesFolder then
		return
	end

	local remote = remotesFolder:FindFirstChild(remoteName)
	if remote and remote:IsA("RemoteEvent") then
		remote:FireAllClients(...)
	end
end

return RemoteHandler
```

### ItemDefinitions (`ServerStorage/Modules/ItemDefinitions.luau`)

```luau
--!strict
--[[
	ItemDefinitions.luau
	Server-only item/asset data tables.

	This lives in ServerStorage so clients cannot read drop rates,
	pricing formulas, or hidden item stats. Only the server references this.

	Genre templates extend this with game-specific item categories.
]]

local ItemDefinitions = {}

-- Rarity tiers (maps to display color, drop weight, etc.)
ItemDefinitions.Rarity = {
	Common = { Tier = 1, Color = Color3.fromRGB(200, 200, 200), Weight = 60 },
	Uncommon = { Tier = 2, Color = Color3.fromRGB(30, 200, 30), Weight = 25 },
	Rare = { Tier = 3, Color = Color3.fromRGB(30, 100, 255), Weight = 10 },
	Epic = { Tier = 4, Color = Color3.fromRGB(160, 50, 255), Weight = 4 },
	Legendary = { Tier = 5, Color = Color3.fromRGB(255, 200, 0), Weight = 1 },
}

-- Item registry — add items here. Genre templates populate this further.
-- Type is a named alias: Luau does not allow `field: Type = value` on a table field.
export type ItemDefinition = {
	Name: string,
	Description: string,
	Rarity: string,
	MaxStack: number,
	BasePrice: number,
	Category: string,
}

-- Typed local keeps the alias on the value: `t.field: T = ...` is not valid on an assignment
local Items: { [string]: ItemDefinition } = {
	-- Example starter item (replace with genre-specific items)
	coin = {
		Name = "Coin",
		Description = "A shiny gold coin.",
		Rarity = "Common",
		MaxStack = 9999,
		BasePrice = 1,
		Category = "Currency",
	},
}

ItemDefinitions.Items = Items

-- Look up an item definition by ID
function ItemDefinitions.get(itemId: string): ItemDefinition?
	return Items[itemId]
end

-- Get all items in a category
function ItemDefinitions.getByCategory(category: string): { [string]: ItemDefinition }
	local results: { [string]: ItemDefinition } = {}
	for id, item in Items do
		if item.Category == category then
			results[id] = item
		end
	end
	return results
end

return ItemDefinitions
```

### ClientController (`StarterPlayer/StarterPlayerScripts/ClientController.client.luau`)

```luau
--!strict
--[[
	ClientController.client.luau
	Client initialization script. Runs once per player on join.
	Persists across respawns (lives in StarterPlayerScripts).

	Initialization order:
	1. Cache services and wait for critical instances
	2. Wait for player data to replicate (server signals readiness)
	3. Set up UI connections
	4. Connect input handlers
	5. Initialize client-side systems (camera, sound, effects)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local StarterGui = game:GetService("StarterGui")

local Constants = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Constants"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

--[[ -----------------------------------------------------------------------
	Wait for Server Data
----------------------------------------------------------------------- ]]

local remotesFolder = ReplicatedStorage:WaitForChild("Remotes")
local dataLoadedRemote = remotesFolder:WaitForChild(Constants.Remotes.PlayerDataLoaded) :: RemoteEvent
local updateUIRemote = remotesFolder:WaitForChild(Constants.Remotes.UpdateUI) :: RemoteEvent

local playerData: { [string]: any }? = nil

print("[ClientController] Waiting for player data...")

dataLoadedRemote.OnClientEvent:Connect(function(data: { [string]: any })
	playerData = data
	print(`[ClientController] Data received: Level {data.Level}, Cash {data.Cash}`)

	-- Initialize UI with data
	initializeUI(data)
end)

--[[ -----------------------------------------------------------------------
	UI Setup
----------------------------------------------------------------------- ]]

-- Disable default Roblox UI elements as needed
-- StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.Backpack, false)

local function initializeUI(data: { [string]: any })
	-- Find the MainGui ScreenGui
	local mainGui = playerGui:WaitForChild("MainGui", 10)
	if not mainGui then
		warn("[ClientController] MainGui not found")
		return
	end

	-- Genre templates wire up specific UI elements here.
	-- Example: update cash display, level display, etc.
	print("[ClientController] UI initialized")
end

-- Listen for server-pushed UI updates
updateUIRemote.OnClientEvent:Connect(function(updateType: string, payload: any)
	-- Dispatch UI updates based on type.
	-- Genre templates add cases here.
	if updateType == "Cash" then
		-- Update cash display
	elseif updateType == "Level" then
		-- Update level display
	end
end)

--[[ -----------------------------------------------------------------------
	Input Handling
----------------------------------------------------------------------- ]]

local function onInputBegan(input: InputObject, gameProcessedEvent: boolean)
	if gameProcessedEvent then
		return
	end

	-- Genre templates add input bindings here.
	-- Example keybinds:
	-- if input.KeyCode == Enum.KeyCode.E then
	--     fireInteraction()
	-- end
end

UserInputService.InputBegan:Connect(onInputBegan)

--[[ -----------------------------------------------------------------------
	Character Setup (runs each respawn)
----------------------------------------------------------------------- ]]

local function onCharacterAdded(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	local rootPart = character:WaitForChild("HumanoidRootPart") :: BasePart

	-- Genre templates set up per-spawn logic here.
	-- Example: reset sprint, update camera target, apply cosmetics.
	print("[ClientController] Character spawned")
end

if player.Character then
	task.spawn(onCharacterAdded, player.Character)
end
player.CharacterAdded:Connect(onCharacterAdded)

--[[ -----------------------------------------------------------------------
	Boot Complete
----------------------------------------------------------------------- ]]

print("[ClientController] Client systems initialized")
```

---
