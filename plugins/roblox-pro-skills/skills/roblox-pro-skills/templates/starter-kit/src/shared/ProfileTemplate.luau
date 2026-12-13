--[[
	The shape of a saved player profile, plus migration from older saves.
	ADD fields freely (old saves get the default). NEVER rename or repurpose a field once the game is live:
	add a new one and migrate in ProfileTemplate.migrate().
]]

local ProfileTemplate = {}

ProfileTemplate.VERSION = 1

function ProfileTemplate.new(): { [string]: any }
	return {
		version = ProfileTemplate.VERSION,
		coins = 0,
		lifetimeCoins = 0,
		upgrades = {}, -- [upgradeId] = level
		passes = {}, -- [passId] = true (cached; the server re-checks ownership on join)
		settings = { music = true, sfx = true },
		stats = { playSeconds = 0, bestScore = 0 },
		tutorialDone = false,
	}
end

-- Fills in missing fields (deeply) from the template; keeps everything the save already has.
local function fill(target: { [string]: any }, defaults: { [string]: any })
	for key, value in defaults do
		if target[key] == nil then
			target[key] = if type(value) == "table" then table.clone(value) else value
		elseif type(value) == "table" and type(target[key]) == "table" then
			fill(target[key], value)
		end
	end
end

function ProfileTemplate.migrate(saved: any): { [string]: any }
	if type(saved) ~= "table" then
		return ProfileTemplate.new()
	end
	fill(saved, ProfileTemplate.new())
	-- Example of a real migration step:
	-- if saved.version < 2 then saved.stats.bestScore = saved.best or 0; saved.best = nil end
	saved.version = ProfileTemplate.VERSION
	return saved
end

return ProfileTemplate
