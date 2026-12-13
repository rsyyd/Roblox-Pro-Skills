--[[
	Pure maths for upgrade prices: no Roblox services, so it runs in the offline Lune tests too.
	Put every formula the economy depends on in modules like this one (pure in, pure out) and test them.
]]

local Costs = {}

export type UpgradeDef = { BaseCost: number, Growth: number, MaxLevel: number, PerLevel: number }

-- Price to go from `level` to `level + 1` (nil when already maxed).
function Costs.nextCost(def: UpgradeDef, level: number): number?
	if level >= def.MaxLevel then
		return nil
	end
	return math.floor(def.BaseCost * def.Growth ^ level + 0.5)
end

-- Total coins to buy every level from 0 up to `level`.
function Costs.totalCost(def: UpgradeDef, level: number): number
	local sum = 0
	for n = 0, math.min(level, def.MaxLevel) - 1 do
		sum += Costs.nextCost(def, n) :: number
	end
	return sum
end

-- Multiplier an upgrade gives at `level` (1 = no bonus).
function Costs.bonus(def: UpgradeDef, level: number): number
	return 1 + def.PerLevel * math.clamp(level, 0, def.MaxLevel)
end

return Costs
