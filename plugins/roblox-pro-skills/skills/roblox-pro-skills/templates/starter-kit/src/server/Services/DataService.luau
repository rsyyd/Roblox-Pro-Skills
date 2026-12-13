--[[
	DataService: loads, autosaves and saves player profiles (one DataStore key per player).

		DataService.get(player)           -> the profile table (nil until loaded)
		DataService.loaded:Connect(fn)    -> fn(player, profile) once a profile is ready
		DataService.changed(player)       -> call after changing a profile; pushes it to the client
		DataService.mode()                -> "datastore" or "memory"

	"memory" mode: when DataStores are unavailable (Studio playing a LOCAL file, or "Enable Studio Access to API
	Services" off) profiles live in memory only and NOTHING SAVES. Every Play then starts as a brand-new player.
	Tell the owner this whenever they test in Studio, so "my progress reset" is not reported as a bug.

	Saving uses UpdateAsync with retries, saves on leave and on shutdown (BindToClose).
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Net = require(Shared.Net)
local ProfileTemplate = require(Shared.ProfileTemplate)

local STORE_NAME = "Profiles_v1" -- change the suffix ONLY to wipe everyone's progress on purpose
local RETRIES = 4

local DataService = {}

local profiles: { [Player]: { [string]: any } } = {}
local store: DataStore? = nil
local currentMode = "memory"

local loadedEvent = Instance.new("BindableEvent")
DataService.loaded = loadedEvent.Event

local function keyFor(player: Player): string
	return "u_" .. player.UserId
end

local function retry<T>(fn: () -> T): (boolean, T?)
	for attempt = 1, RETRIES do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		warn(("[DataService] attempt %d failed: %s"):format(attempt, tostring(result)))
		task.wait(attempt * 1.5)
	end
	return false, nil
end

function DataService.mode(): string
	return currentMode
end

function DataService.get(player: Player): { [string]: any }?
	return profiles[player]
end

-- Sends the profile to its owner (the client keeps a read-only copy for the UI).
function DataService.changed(player: Player)
	local profile = profiles[player]
	if profile then
		Net.event("Profile"):FireClient(player, profile)
	end
end

local function save(player: Player)
	local profile = profiles[player]
	if profile == nil or store == nil then
		return
	end
	local ok = retry(function()
		return (store :: DataStore):UpdateAsync(keyFor(player), function()
			return profile
		end)
	end)
	if not ok then
		warn("[DataService] could not save " .. player.Name)
	end
end

local function load(player: Player)
	local saved = nil
	if store then
		local ok, result = retry(function()
			return (store :: DataStore):GetAsync(keyFor(player))
		end)
		if not ok then
			-- Never hand out a fresh profile that would later OVERWRITE a real save.
			player:Kick("Could not load your save. Please rejoin in a minute.")
			return
		end
		saved = result
	end
	if player.Parent ~= Players then
		return
	end
	local profile = ProfileTemplate.migrate(saved)
	if saved == nil then
		profile.coins = Config.Game.StartCoins
	end
	profiles[player] = profile
	DataService.changed(player)
	loadedEvent:Fire(player, profile)
end

function DataService.init()
	local ok, result = pcall(function()
		local s = DataStoreService:GetDataStore(STORE_NAME)
		s:GetAsync("__probe") -- throws when API access is off / place not published
		return s
	end)
	if ok then
		store = result
		currentMode = "datastore"
	else
		warn("[DataService] DataStores unavailable: MEMORY mode, nothing will save (" .. tostring(result) .. ")")
	end
	Net.event("Profile") -- create the remote up front
end

function DataService.start()
	Players.PlayerAdded:Connect(load)
	for _, player in Players:GetPlayers() do
		task.spawn(load, player)
	end
	Players.PlayerRemoving:Connect(function(player)
		save(player)
		profiles[player] = nil
	end)
	game:BindToClose(function()
		local pending = 0
		for player in profiles do
			pending += 1
			task.spawn(function()
				save(player)
				pending -= 1
			end)
		end
		local deadline = os.clock() + 25
		while pending > 0 and os.clock() < deadline do
			task.wait(0.2)
		end
	end)
	task.spawn(function()
		while true do
			task.wait(Config.Game.AutosaveSeconds)
			for player in profiles do
				task.spawn(save, player)
			end
		end
	end)
end

return DataService
