-- Economy tests. Add one for every formula and every "the owner asked for X" rule, so it never silently breaks.
return function(T, Shared)
	local Config = T.Shim.require(Shared.Config)
	local Costs = T.Shim.require(Shared.Economy.Costs)
	local ProfileTemplate = T.Shim.require(Shared.ProfileTemplate)

	local speed = Config.Game.Upgrades.Speed

	T.test("first level costs the base cost", function()
		T.eq(Costs.nextCost(speed, 0), speed.BaseCost)
	end)

	T.test("prices go up every level", function()
		for level = 0, speed.MaxLevel - 2 do
			T.check((Costs.nextCost(speed, level + 1) :: number) > (Costs.nextCost(speed, level) :: number))
		end
	end)

	T.test("no price once maxed", function()
		T.eq(Costs.nextCost(speed, speed.MaxLevel), nil)
	end)

	T.test("bonus grows with level and caps at max", function()
		T.near(Costs.bonus(speed, 0), 1)
		T.near(Costs.bonus(speed, speed.MaxLevel + 10), Costs.bonus(speed, speed.MaxLevel))
	end)

	T.test("old saves gain new fields without losing coins", function()
		local migrated = ProfileTemplate.migrate({ coins = 123, upgrades = { Speed = 2 } })
		T.eq(migrated.coins, 123)
		T.eq(migrated.upgrades.Speed, 2)
		T.eq(migrated.tutorialDone, false)
		T.eq(migrated.version, ProfileTemplate.VERSION)
	end)
end
