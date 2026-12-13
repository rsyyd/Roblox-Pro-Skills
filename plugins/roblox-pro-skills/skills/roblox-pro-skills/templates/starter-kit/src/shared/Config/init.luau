--[[
	Config: EVERY tunable number in the game lives in a module in this folder, never inline in code.
	The owner asks "make X a bit easier / faster / cheaper" all the time; with config files that is a one-line
	change the agent can point to ("Config.Game.LandingTolerance 0.07 -> 0.09").

		local Config = require(ReplicatedStorage.Shared.Config)
		print(Config.Game.StartCoins)

	Sub-modules load lazily the first time they are read.
]]

local Config = {}

return setmetatable(Config, {
	__index = function(self, key)
		local module = script:FindFirstChild(key)
		if module == nil then
			error("Config." .. tostring(key) .. " does not exist", 2)
		end
		local value = require(module)
		rawset(self, key, value)
		return value
	end,
})
