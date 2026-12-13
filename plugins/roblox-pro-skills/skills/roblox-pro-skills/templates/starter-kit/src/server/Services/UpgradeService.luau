--[[
	UpgradeService: example of a server-authoritative purchase.
	The client asks "buy Speed"; the server checks the price (from Config + Economy/Costs), the player's coins and
	the max level, then changes the profile. The client never sends a price or an amount.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Costs = require(Shared.Economy.Costs)
local Net = require(Shared.Net)

local DataService = require(script.Parent.DataService)

local UpgradeService = {}

local lastBuy: { [Player]: number } = {}

local function buy(player: Player, upgradeId: any): (boolean, string?)
	if type(upgradeId) ~= "string" then
		return false, "bad request"
	end
	local def = Config.Game.Upgrades[upgradeId]
	local profile = DataService.get(player)
	if def == nil or profile == nil then
		return false, "unknown upgrade"
	end
	-- simple rate limit: 10 purchases a second is plenty for a human
	local now = os.clock()
	if lastBuy[player] and now - lastBuy[player] < 0.1 then
		return false, "too fast"
	end
	lastBuy[player] = now

	local level = profile.upgrades[upgradeId] or 0
	local price = Costs.nextCost(def, level)
	if price == nil then
		return false, "maxed"
	end
	if profile.coins < price then
		return false, "not enough coins"
	end
	profile.coins -= price
	profile.upgrades[upgradeId] = level + 1
	DataService.changed(player)
	return true, nil
end

function UpgradeService.init()
	Net.fn("BuyUpgrade").OnServerInvoke = buy
end

return UpgradeService
