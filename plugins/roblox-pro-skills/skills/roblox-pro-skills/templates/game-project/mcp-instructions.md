<!-- origin: legacy-lessons -->
# Game Project Template: Mcp Instructions

> Scaffolding the project through MCP Studio tools.
> Verify against current docs before relying on details.

## MCP Scaffold Instructions

Use this Luau code with the `execute_luau` MCP tool (Community MCP full mode) to create the entire folder structure and script sources in Studio automatically.

Run this as a **single `execute_luau` call** from the server context:

```luau
--[[
	MCP Scaffold Creator
	Creates the universal game scaffold folder structure and scripts in Roblox Studio.
	Execute via the MCP execute_luau tool.
]]

local ServerScriptService = game:GetService("ServerScriptService")
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")
local StarterPlayer = game:GetService("StarterPlayer")

-- Helper: create a folder if it doesn't exist
local function ensureFolder(parent: Instance, name: string): Folder
	local existing = parent:FindFirstChild(name)
	if existing and existing:IsA("Folder") then
		return existing
	end
	if existing then
		existing:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = name
	folder.Parent = parent
	return folder
end

-- Helper: create a script with source
local function createScript(parent: Instance, name: string, className: string, source: string): Instance
	local existing = parent:FindFirstChild(name)
	if existing then
		existing:Destroy()
	end
	local script = Instance.new(className)
	script.Name = name
	script.Source = source
	script.Parent = parent
	return script
end

-- Helper: create a ScreenGui
local function ensureScreenGui(parent: Instance, name: string): ScreenGui
	local existing = parent:FindFirstChild(name)
	if existing and existing:IsA("ScreenGui") then
		return existing
	end
	if existing then
		existing:Destroy()
	end
	local gui = Instance.new("ScreenGui")
	gui.Name = name
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Parent = parent
	return gui
end

print("Creating scaffold folders...")

-- ServerStorage
local ssModules = ensureFolder(ServerStorage, "Modules")
local ssAssets = ensureFolder(ServerStorage, "Assets")

-- ReplicatedStorage
local rsShared = ensureFolder(ReplicatedStorage, "Shared")
local rsRemotes = ensureFolder(ReplicatedStorage, "Remotes")
local rsAssets = ensureFolder(ReplicatedStorage, "Assets")

-- StarterGui
local mainGui = ensureScreenGui(StarterGui, "MainGui")

-- StarterPlayerScripts
local sps = StarterPlayer:FindFirstChild("StarterPlayerScripts")

-- Workspace
local mapFolder = ensureFolder(workspace, "Map")

print("Folders created. Creating scripts...")

-----------------------------------------------------------------------
-- Constants (ReplicatedStorage/Shared/Constants)
-----------------------------------------------------------------------
createScript(rsShared, "Constants", "ModuleScript", [[
--!strict
local Constants = {
	SAVE_INTERVAL = 300,
	DATA_STORE_NAME = "PlayerData_v1",
	MAX_REMOTE_RATE = 30,
	REMOTE_WINDOW = 10,
	REMOTE_COOLDOWN = 1,
	REMOTE_KICK_THRESHOLD = 5,
	MAX_HEALTH = 100,
	WALK_SPEED = 16,
	SPRINT_SPEED = 24,
	INTERACTION_RANGE = 15,
	Remotes = {
		PlayerDataLoaded = "PlayerDataLoaded",
		RequestAction = "RequestAction",
		UpdateUI = "UpdateUI",
	},
}
return Constants
]])

-----------------------------------------------------------------------
-- Types (ReplicatedStorage/Shared/Types)
-----------------------------------------------------------------------
createScript(rsShared, "Types", "ModuleScript", [[
--!strict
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

export type ValidatorFn = (player: Player, ...any) -> (boolean, string?)
export type RemoteHandlerFn = (player: Player, ...any) -> ()

return nil
]])

-----------------------------------------------------------------------
-- ItemDefinitions (ServerStorage/Modules/ItemDefinitions)
-----------------------------------------------------------------------
createScript(ssModules, "ItemDefinitions", "ModuleScript", [[
--!strict
local ItemDefinitions = {}

ItemDefinitions.Rarity = {
	Common = { Tier = 1, Color = Color3.fromRGB(200, 200, 200), Weight = 60 },
	Uncommon = { Tier = 2, Color = Color3.fromRGB(30, 200, 30), Weight = 25 },
	Rare = { Tier = 3, Color = Color3.fromRGB(30, 100, 255), Weight = 10 },
	Epic = { Tier = 4, Color = Color3.fromRGB(160, 50, 255), Weight = 4 },
	Legendary = { Tier = 5, Color = Color3.fromRGB(255, 200, 0), Weight = 1 },
}

ItemDefinitions.Items = {
	coin = {
		Name = "Coin",
		Description = "A shiny gold coin.",
		Rarity = "Common",
		MaxStack = 9999,
		BasePrice = 1,
		Category = "Currency",
	},
}

function ItemDefinitions.get(itemId)
	return ItemDefinitions.Items[itemId]
end

function ItemDefinitions.getByCategory(category)
	local results = {}
	for id, item in ItemDefinitions.Items do
		if item.Category == category then
			results[id] = item
		end
	end
	return results
end

return ItemDefinitions
]])

-----------------------------------------------------------------------
-- DataManager (ServerScriptService/DataManager)
-- Stored as ModuleScript so GameManager can require it
-----------------------------------------------------------------------
createScript(ServerScriptService, "DataManager", "ModuleScript", [[
--!strict
local Players = game:GetService("Players")
local DataStoreService = game:GetService("DataStoreService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Constants = require(ReplicatedStorage.Shared.Constants)

local DataManager = {}

local PROFILE_TEMPLATE = {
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

local dataStore = DataStoreService:GetDataStore(Constants.DATA_STORE_NAME)
local playerDataCache = {}
local MAX_RETRIES = 3
local RETRY_DELAY = 2

local function deepClone(original)
	local clone = {}
	for key, value in original do
		if typeof(value) == "table" then
			clone[key] = deepClone(value)
		else
			clone[key] = value
		end
	end
	return clone
end

local function reconcile(data, template)
	for key, default in template do
		if data[key] == nil then
			if typeof(default) == "table" then
				data[key] = deepClone(default)
			else
				data[key] = default
			end
		elseif typeof(default) == "table" and typeof(data[key]) == "table" then
			reconcile(data[key], default)
		end
	end
end

local function validateData(data)
	if typeof(data) ~= "table" then return false end
	if typeof(data.Cash) ~= "number" or data.Cash ~= data.Cash then return false end
	if typeof(data.Level) ~= "number" or data.Level < 1 then return false end
	return true
end

local function getKey(player)
	return "Player_" .. player.UserId
end

local function loadData(player)
	local key = getKey(player)
	for attempt = 1, MAX_RETRIES do
		local success, result = pcall(function()
			return dataStore:GetAsync(key)
		end)
		if success then
			local data = result or deepClone(PROFILE_TEMPLATE)
			reconcile(data, PROFILE_TEMPLATE)
			if data.Statistics.JoinedTimestamp == 0 then
				data.Statistics.JoinedTimestamp = os.time()
			end
			data.Statistics.GamesPlayed += 1
			return data
		end
		warn("[DataManager] Load attempt " .. attempt .. "/" .. MAX_RETRIES .. " failed for " .. player.Name .. ": " .. tostring(result))
		if attempt < MAX_RETRIES then
			task.wait(RETRY_DELAY * attempt)
		end
	end
	return nil
end

local function saveData(player)
	local data = playerDataCache[player]
	if not data then return false end
	if not validateData(data) then
		warn("[DataManager] Invalid data for " .. player.Name .. ", skipping save")
		return false
	end
	local key = getKey(player)
	for attempt = 1, MAX_RETRIES do
		local success, err = pcall(function()
			dataStore:UpdateAsync(key, function()
				return data
			end)
		end)
		if success then return true end
		warn("[DataManager] Save attempt " .. attempt .. "/" .. MAX_RETRIES .. " failed for " .. player.Name .. ": " .. tostring(err))
		if attempt < MAX_RETRIES then
			task.wait(RETRY_DELAY * attempt)
		end
	end
	warn("[DataManager] All save retries exhausted for " .. player.Name)
	return false
end

function DataManager.init()
	print("[DataManager] Initialized")
end

function DataManager.loadPlayer(player)
	local data = loadData(player)
	if not data then
		player:Kick("Failed to load your data. Please rejoin.")
		return
	end
	if not player:IsDescendantOf(Players) then return end
	playerDataCache[player] = data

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

	local remotes = ReplicatedStorage:FindFirstChild("Remotes")
	if remotes then
		local remote = remotes:FindFirstChild(Constants.Remotes.PlayerDataLoaded)
		if remote and remote:IsA("RemoteEvent") then
			remote:FireClient(player, { Cash = data.Cash, Level = data.Level, Experience = data.Experience })
		end
	end
	print("[DataManager] Loaded data for " .. player.Name)
end

function DataManager.unloadPlayer(player)
	local data = playerDataCache[player]
	if data then
		local leaderstats = player:FindFirstChild("leaderstats")
		if leaderstats then
			local cashVal = leaderstats:FindFirstChild("Cash")
			if cashVal and cashVal:IsA("IntValue") then data.Cash = cashVal.Value end
			local lvlVal = leaderstats:FindFirstChild("Level")
			if lvlVal and lvlVal:IsA("IntValue") then data.Level = lvlVal.Value end
		end
		saveData(player)
		playerDataCache[player] = nil
	end
	print("[DataManager] Unloaded data for " .. player.Name)
end

function DataManager.getData(player)
	return playerDataCache[player]
end

function DataManager.setData(player, key, value)
	local data = playerDataCache[player]
	if not data then return false end
	data[key] = value
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local stat = leaderstats:FindFirstChild(key)
		if stat and stat:IsA("IntValue") and typeof(value) == "number" then
			stat.Value = math.floor(value)
		end
	end
	return true
end

function DataManager.updateData(player, key, transform)
	local data = playerDataCache[player]
	if not data then return false end
	local newValue = transform(data[key])
	return DataManager.setData(player, key, newValue)
end

function DataManager.saveAllPlayers()
	for player in playerDataCache do
		task.spawn(saveData, player)
	end
end

function DataManager.saveAllPlayersSync()
	local allPlayers = Players:GetPlayers()
	local remaining = #allPlayers
	if remaining == 0 then return end
	local finished = Instance.new("BindableEvent")
	for _, player in allPlayers do
		task.spawn(function()
			saveData(player)
			remaining -= 1
			if remaining <= 0 then finished:Fire() end
		end)
	end
	task.delay(25, function() finished:Fire() end)
	finished.Event:Wait()
	finished:Destroy()
	print("[DataManager] Shutdown save complete")
end

function DataManager.getProfileTemplate()
	return deepClone(PROFILE_TEMPLATE)
end

return DataManager
]])

-----------------------------------------------------------------------
-- RemoteHandler (ServerScriptService/RemoteHandler)
-- Stored as ModuleScript so GameManager can require it
-----------------------------------------------------------------------
createScript(ServerScriptService, "RemoteHandler", "ModuleScript", [[
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Constants = require(ReplicatedStorage.Shared.Constants)

local RemoteHandler = {}

local rateLimitData = {}
local cooldownData = {}
local violationCounts = {}

local function checkRateLimit(player, remoteName, maxRequests)
	local now = os.clock()
	local windowSeconds = Constants.REMOTE_WINDOW
	if not rateLimitData[player] then rateLimitData[player] = {} end
	local playerRates = rateLimitData[player]
	if not playerRates[remoteName] then playerRates[remoteName] = {} end
	local timestamps = playerRates[remoteName]
	local windowStart = now - windowSeconds
	local pruned = {}
	for _, ts in timestamps do
		if ts > windowStart then table.insert(pruned, ts) end
	end
	playerRates[remoteName] = pruned
	if #pruned >= maxRequests then
		violationCounts[player] = (violationCounts[player] or 0) + 1
		warn("[RemoteHandler] Rate limited " .. player.Name .. " on " .. remoteName)
		if violationCounts[player] >= Constants.REMOTE_KICK_THRESHOLD then
			task.defer(function() player:Kick("Too many requests.") end)
		end
		return false
	end
	table.insert(pruned, now)
	playerRates[remoteName] = pruned
	return true
end

local function checkCooldown(player, remoteName, cooldownSeconds)
	local now = os.clock()
	if not cooldownData[player] then cooldownData[player] = {} end
	local lastUsed = cooldownData[player][remoteName]
	if lastUsed and (now - lastUsed) < cooldownSeconds then return false end
	cooldownData[player][remoteName] = now
	return true
end

function RemoteHandler.init()
	local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotesFolder then
		remotesFolder = Instance.new("Folder")
		remotesFolder.Name = "Remotes"
		remotesFolder.Parent = ReplicatedStorage
	end
	RemoteHandler.createRemote(Constants.Remotes.PlayerDataLoaded, "Event")
	RemoteHandler.createRemote(Constants.Remotes.UpdateUI, "Event")
	print("[RemoteHandler] Initialized")
end

function RemoteHandler.createRemote(name, remoteType)
	local remotesFolder = ReplicatedStorage:WaitForChild("Remotes")
	local existing = remotesFolder:FindFirstChild(name)
	if existing then return existing end
	local remote
	if remoteType == "Function" then
		remote = Instance.new("RemoteFunction")
	else
		remote = Instance.new("RemoteEvent")
	end
	remote.Name = name
	remote.Parent = remotesFolder
	return remote
end

function RemoteHandler.register(config)
	local remote = RemoteHandler.createRemote(config.Name, config.Type)
	local cooldownSeconds = config.Cooldown or 0
	local maxRate = config.RateLimit or Constants.MAX_REMOTE_RATE

	if config.Type == "Event" then
		remote.OnServerEvent:Connect(function(player, ...)
			if not checkRateLimit(player, config.Name, maxRate) then return end
			if cooldownSeconds > 0 then
				if not checkCooldown(player, config.Name, cooldownSeconds) then return end
			end
			if config.Validator then
				local valid, reason = config.Validator(player, ...)
				if not valid then
					warn("[RemoteHandler] Validation failed for " .. player.Name .. " on " .. config.Name .. ": " .. (reason or "unknown"))
					return
				end
			end
			config.Handler(player, ...)
		end)
	elseif config.Type == "Function" then
		remote.OnServerInvoke = function(player, ...)
			if not checkRateLimit(player, config.Name, maxRate) then return nil end
			if cooldownSeconds > 0 then
				if not checkCooldown(player, config.Name, cooldownSeconds) then return nil end
			end
			if config.Validator then
				local valid, reason = config.Validator(player, ...)
				if not valid then
					warn("[RemoteHandler] Validation failed for " .. player.Name .. " on " .. config.Name)
					return nil
				end
			end
			return config.Handler(player, ...)
		end
	end
	print("[RemoteHandler] Registered remote: " .. config.Name)
end

function RemoteHandler.cleanupPlayer(player)
	rateLimitData[player] = nil
	cooldownData[player] = nil
	violationCounts[player] = nil
end

function RemoteHandler.fireClient(remoteName, player, ...)
	local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotesFolder then return end
	local remote = remotesFolder:FindFirstChild(remoteName)
	if remote and remote:IsA("RemoteEvent") then
		remote:FireClient(player, ...)
	end
end

function RemoteHandler.fireAllClients(remoteName, ...)
	local remotesFolder = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotesFolder then return end
	local remote = remotesFolder:FindFirstChild(remoteName)
	if remote and remote:IsA("RemoteEvent") then
		remote:FireAllClients(...)
	end
end

return RemoteHandler
]])

-----------------------------------------------------------------------
-- GameManager (ServerScriptService/GameManager — the entry-point Script)
-----------------------------------------------------------------------
createScript(ServerScriptService, "GameManager", "Script", [[
--!strict
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Constants = require(ReplicatedStorage.Shared.Constants)
local DataManager = require(ServerScriptService.DataManager)
local RemoteHandler = require(ServerScriptService.RemoteHandler)

local isInitialized = false
local isRunning = false

local function createRemoteFolder()
	local existing = ReplicatedStorage:FindFirstChild("Remotes")
	if existing then return existing end
	local folder = Instance.new("Folder")
	folder.Name = "Remotes"
	folder.Parent = ReplicatedStorage
	return folder
end

local function onPlayerAdded(player)
	DataManager.loadPlayer(player)
end

local function onPlayerRemoving(player)
	DataManager.unloadPlayer(player)
	RemoteHandler.cleanupPlayer(player)
end

-- Init
print("[GameManager] Initializing...")
createRemoteFolder()
DataManager.init()
RemoteHandler.init()

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)

for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end

isInitialized = true
print("[GameManager] Initialization complete")

-- Game loop
isRunning = true
local autoSaveTimer = 0

RunService.Heartbeat:Connect(function(dt)
	if not isRunning then return end
	autoSaveTimer += dt
	if autoSaveTimer >= Constants.SAVE_INTERVAL then
		autoSaveTimer = 0
		DataManager.saveAllPlayers()
	end
end)

game:BindToClose(function()
	isRunning = false
	print("[GameManager] Server shutting down, saving all data...")
	DataManager.saveAllPlayersSync()
end)

print("[GameManager] Game loop started")
]])

-----------------------------------------------------------------------
-- ClientController (StarterPlayerScripts/ClientController)
-----------------------------------------------------------------------
createScript(sps, "ClientController", "LocalScript", [[
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Constants = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Constants"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")

local remotesFolder = ReplicatedStorage:WaitForChild("Remotes")
local dataLoadedRemote = remotesFolder:WaitForChild(Constants.Remotes.PlayerDataLoaded)
local updateUIRemote = remotesFolder:WaitForChild(Constants.Remotes.UpdateUI)

local playerData = nil

local function initializeUI(data)
	local mainGui = playerGui:WaitForChild("MainGui", 10)
	if not mainGui then
		warn("[ClientController] MainGui not found")
		return
	end
	print("[ClientController] UI initialized")
end

dataLoadedRemote.OnClientEvent:Connect(function(data)
	playerData = data
	print("[ClientController] Data received: Level " .. data.Level .. ", Cash " .. data.Cash)
	initializeUI(data)
end)

updateUIRemote.OnClientEvent:Connect(function(updateType, payload)
	-- Dispatch UI updates by type
end)

UserInputService.InputBegan:Connect(function(input, gameProcessed)
	if gameProcessed then return end
	-- Add input bindings here
end)

local function onCharacterAdded(character)
	local humanoid = character:WaitForChild("Humanoid")
	local rootPart = character:WaitForChild("HumanoidRootPart")
	print("[ClientController] Character spawned")
end

if player.Character then
	task.spawn(onCharacterAdded, player.Character)
end
player.CharacterAdded:Connect(onCharacterAdded)

print("[ClientController] Client systems initialized")
]])

print("")
print("=== SCAFFOLD COMPLETE ===")
print("Created:")
print("  ServerScriptService/GameManager (Script)")
print("  ServerScriptService/DataManager (ModuleScript)")
print("  ServerScriptService/RemoteHandler (ModuleScript)")
print("  ServerStorage/Modules/ItemDefinitions (ModuleScript)")
print("  ServerStorage/Assets/ (Folder)")
print("  ReplicatedStorage/Shared/Constants (ModuleScript)")
print("  ReplicatedStorage/Shared/Types (ModuleScript)")
print("  ReplicatedStorage/Remotes/ (Folder)")
print("  ReplicatedStorage/Assets/ (Folder)")
print("  StarterGui/MainGui (ScreenGui)")
print("  StarterPlayerScripts/ClientController (LocalScript)")
print("  Workspace/Map/ (Folder)")
print("")
print("Next: Apply a genre template to add game-specific systems.")
```

For the **standard MCP** (official 6-tool server), split the scaffold code into multiple `run_code` calls -- one per script -- since `run_code` may have shorter execution limits. Create folders first, then scripts one at a time.

---
