-- Core tuning for the game. Keep a comment on every value saying what it does and what "bigger" means.
return {
	StartCoins = 0, -- coins a brand-new player starts with
	AutosaveSeconds = 60, -- how often profiles are saved while playing
	MaxPlayers = 12, -- (documentation only: set the real value in Creator Hub > Places > Access)

	-- Upgrades: cost of level n = BaseCost * Growth^(n-1), rounded. Bigger Growth = slower progression.
	Upgrades = {
		Speed = { BaseCost = 25, Growth = 1.35, MaxLevel = 50, PerLevel = 0.04 },
		Luck = { BaseCost = 40, Growth = 1.45, MaxLevel = 25, PerLevel = 0.02 },
	},
}
