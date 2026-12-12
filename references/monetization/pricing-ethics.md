<!-- origin: legacy-lessons -->
# Monetization: Pricing Ethics

> Pricing, DevEx math, premium payouts, ads, and ethical monetization.
> Verify against current docs before relying on details.

## Contents

- [Premium Payouts](#premium-payouts)
  - [Detecting Premium Players](#detecting-premium-players)
  - [Premium Upsell](#premium-upsell)
- [Rewarded Video Ads (2026)](#rewarded-video-ads-2026)
  - [Implementation via AdService](#implementation-via-adservice)
  - [Placement Best Practices](#placement-best-practices)
  - [Recommended Reward Value](#recommended-reward-value)
- [Pricing Strategy](#pricing-strategy)
  - [Common Roblox Price Points](#common-roblox-price-points)
  - [Pricing Tactics](#pricing-tactics)
- [DevEx Math](#devex-math)
  - [Exchange Rate](#exchange-rate)
  - [Revenue Projection Formulas](#revenue-projection-formulas)
  - [Break-Even Calculations](#break-even-calculations)
- [Ethical Monetization](#ethical-monetization)
  - [Do](#do)
  - [Do Not](#do-not)
- [Best Practices](#best-practices)
  - [Server-Side Purchase Verification (Always)](#server-side-purchase-verification-always)
  - [Graceful Failure Handling](#graceful-failure-handling)
  - [Receipt Logging](#receipt-logging)
  - [Test Purchases in Studio](#test-purchases-in-studio)
  - [Natural Purchase Prompt Placement](#natural-purchase-prompt-placement)
- [Anti-Patterns](#anti-patterns)
  - [Client-Side Purchase Granting (Exploitable)](#client-side-purchase-granting-exploitable)
  - [Improper ProcessReceipt Handling](#improper-processreceipt-handling)
  - [Aggressive Popup Spam](#aggressive-popup-spam)
  - [Misleading Descriptions](#misleading-descriptions)
  - [Hiding Costs](#hiding-costs)

---

## Premium Payouts

Roblox automatically pays developers based on how much time **Premium subscribers** spend in their game. There is no purchase prompt; you earn passively. The more engagement time from Premium players, the higher the payout.

### Detecting Premium Players

```luau
-- ServerScriptService/PremiumService.lua
local Players = game:GetService("Players")

local function grantPremiumPerks(player: Player)
	player:SetAttribute("IsPremium", true)

	-- Example perks to incentivize Premium play time:
	-- Extra daily reward, exclusive cosmetics, bonus XP, premium-only areas
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local coins = leaderstats:FindFirstChild("Coins")
		if coins then
			coins.Value += 50 -- daily Premium login bonus
		end
	end
end

local function revokePremiumPerks(player: Player)
	player:SetAttribute("IsPremium", false)
end

local function onPlayerAdded(player: Player)
	-- Check on join
	if player.MembershipType == Enum.MembershipType.Premium then
		grantPremiumPerks(player)
	end

	-- Real-time detection: player may subscribe or unsubscribe mid-session
	player:GetPropertyChangedSignal("MembershipType"):Connect(function()
		if player.MembershipType == Enum.MembershipType.Premium then
			grantPremiumPerks(player)
		else
			revokePremiumPerks(player)
		end
	end)
end

for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end
Players.PlayerAdded:Connect(onPlayerAdded)
```

### Premium Upsell

You can prompt non-Premium players to subscribe:

```luau
-- Client-side: prompt a Premium subscription upsell
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

local player = Players.LocalPlayer

if player.MembershipType ~= Enum.MembershipType.Premium then
	MarketplaceService:PromptPremiumPurchase(player)
end

-- Listen for result
MarketplaceService.PromptPremiumPurchaseFinished:Connect(function()
	-- MembershipType will update automatically on the server if they subscribed
end)
```

---

## Rewarded Video Ads (2026)

Roblox's ad monetization system allows players to opt-in to watching a short video ad in exchange for an in-game reward. Revenue is generated per completed view.

### Implementation via AdService

```luau
-- ServerScriptService/RewardedAdService.lua
local AdService = game:GetService("AdService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- RemoteEvent for client to request an ad
local requestAdEvent = Instance.new("RemoteEvent")
requestAdEvent.Name = "RequestRewardedAd"
requestAdEvent.Parent = ReplicatedStorage

local adCooldowns: { [number]: number } = {}
local COOLDOWN_SECONDS = 300 -- 5-minute cooldown between ads

requestAdEvent.OnServerEvent:Connect(function(player: Player)
	local now = os.time()
	local lastAd = adCooldowns[player.UserId] or 0

	if now - lastAd < COOLDOWN_SECONDS then
		local remaining = COOLDOWN_SECONDS - (now - lastAd)
		warn(`[Ads] {player.Name} on cooldown, {remaining}s remaining`)
		return
	end

	-- Grant the reward after confirmed view
	local leaderstats = player:FindFirstChild("leaderstats")
	if leaderstats then
		local coins = leaderstats:FindFirstChild("Coins")
		if coins then
			coins.Value += 25 -- reward equivalent to 3-10 Robux value
		end
	end

	adCooldowns[player.UserId] = now
	print(`[Ads] Granted rewarded ad bonus to {player.Name}`)
end)

Players.PlayerRemoving:Connect(function(player: Player)
	adCooldowns[player.UserId] = nil
end)
```

### Placement Best Practices

| Placement | Why It Works |
|---|---|
| **Between rounds** | Natural break; player is already waiting |
| **In lobby / waiting area** | Low-stakes moment; player has nothing else to do |
| **After death (optional revive)** | High motivation to watch; clear value proposition |
| **Daily bonus multiplier** | "Watch ad to double your daily reward" |
| **Cosmetic preview** | "Watch ad to try this skin for 1 hour" |

**Avoid:** Mid-gameplay interruptions, mandatory ads, ads that block progression.

### Recommended Reward Value

- **3-10 Robux equivalent value** per completed view
- Too low: players will not bother watching
- Too high: undermines paid product sales
- Sweet spot: meaningful but not game-breaking (e.g., 25-50 coins when 100 coins costs 25 Robux)

---

## Pricing Strategy

### Common Roblox Price Points

| Robux | Typical Use |
|---|---|
| **25** | Minimum viable price. Small cosmetic, single-use consumable |
| **50** | Minor cosmetic pack, small currency bundle |
| **75** | Mid-tier consumable, trail effect, small pet |
| **100** | Standard GamePass, decent currency pack |
| **250** | Premium GamePass (2x coins, VIP), mid currency bundle |
| **500** | Major GamePass (significant gameplay advantage), large currency pack |
| **1,000** | Top-tier GamePass, mega currency bundle |
| **2,500+** | Whale-tier only. Use sparingly |

### Pricing Tactics

**Anchoring:** Show the most expensive option first in the shop UI. When a player sees "Mega Pack: 1,000 Robux" first, the "Starter Pack: 100 Robux" feels like a bargain by comparison.

**Bundle Value:** Offer multi-item bundles at a per-unit discount:
- 100 Coins = 50 Robux (0.50 Robux/coin)
- 300 Coins = 100 Robux (0.33 Robux/coin) -- "Best Value" tag
- 1,000 Coins = 250 Robux (0.25 Robux/coin) -- "Most Popular" tag

**Minimum Price Floor:** Do not price anything below **25 Robux**. Roblox takes a 30% marketplace fee, and extremely low-priced items generate negligible revenue while still requiring full implementation and support effort.

**Odd Pricing:** 49 Robux feels cheaper than 50 Robux. 99 feels cheaper than 100. Roblox players respond to this the same way real-world consumers do.

**Limited-Time Offers:** Create urgency with rotating shop items or seasonal GamePasses. Fear of missing out (FOMO) drives conversions, but use ethically (see Section 8).

---

## DevEx Math

### Exchange Rate

As of 2026, the Developer Exchange (DevEx) rate is approximately:

> **1 Robux earned = ~$0.0035 USD**

This means:
- **30,000 Robux** (minimum cashout) = ~**$105 USD**
- **100,000 Robux** = ~**$350 USD**
- **1,000,000 Robux** = ~**$3,500 USD**

### Revenue Projection Formulas

```text
Daily Revenue (Robux) = DAU x Conversion Rate x Average Purchase (Robux)

Monthly Revenue (Robux) = Daily Revenue x 30

Monthly Revenue (USD) = Monthly Revenue (Robux) x 0.0035
```

**Example projections at different scales:**

| DAU | Conversion Rate | Avg Purchase | Daily Robux | Monthly USD |
|---|---|---|---|---|
| 100 | 2% | 100 R$ | 200 | $21 |
| 1,000 | 2% | 100 R$ | 2,000 | $210 |
| 10,000 | 3% | 150 R$ | 45,000 | $4,725 |
| 100,000 | 3% | 150 R$ | 450,000 | $47,250 |

**Typical conversion rates on Roblox:** 1-5% of DAU makes a purchase on any given day. Well-optimized games with strong shop design reach the higher end.

**Premium Payout addition:** Premium Payouts add roughly 10-30% on top of direct purchase revenue depending on your Premium player ratio and engagement quality.

### Break-Even Calculations

```text
Hours spent developing = X
Hourly rate target = $Y/hr
Required total earnings = X * Y
Required Robux = (X * Y) / 0.0035
Required paying players = Required Robux / Average Purchase
```

---

## Ethical Monetization

Roblox's audience skews young (a significant portion is under 16). This carries a responsibility to monetize fairly. Roblox also actively enforces policies against predatory practices.

### Do

- **Provide genuine value** for every purchase. The player should feel good about what they got.
- **Disclose odds** on any randomized rewards (loot boxes, mystery eggs, random pet hatching). Display exact percentages.
- **Allow core gameplay for free.** Free players should enjoy the full game loop. Purchases should enhance, not gate.
- **Price transparently.** Show the Robux cost clearly before any purchase prompt.
- **Offer earnable alternatives.** If a cosmetic costs 100 Robux, also let players earn it after 10 hours of gameplay.
- **Respect declining.** If a player closes a purchase prompt, do not immediately re-prompt.

### Do Not

- **No pay-to-win in competitive modes.** If your game has PvP, purchased items should not provide a statistical advantage.
- **No hidden costs.** Never require a chain of purchases to unlock something ("buy A to unlock B to unlock C").
- **No artificial scarcity manipulation.** "Only 3 left!" when supply is unlimited is deceptive.
- **No pressure tactics on children.** Countdown timers, social pressure ("your friend bought this!"), and guilt messaging are inappropriate.
- **No paywalled progression.** Never block a player from advancing in the story or level because they have not purchased something.
- **No misleading descriptions.** GamePass and product descriptions must accurately reflect what the player receives.

---

## Best Practices

### Server-Side Purchase Verification (Always)

Never grant items from the client. A client script can prompt a purchase, but the grant must always happen in a ServerScript via `ProcessReceipt` (for products) or `PromptGamePassPurchaseFinished` (for GamePasses, verified with `UserOwnsGamePassAsync`).

### Graceful Failure Handling

```luau
-- Wrap every MarketplaceService call in pcall
local success, result = pcall(function()
	return MarketplaceService:UserOwnsGamePassAsync(player.UserId, passId)
end)

if not success then
	-- API is down or rate-limited. Fail gracefully.
	warn(`[Purchase] API call failed: {result}`)
	-- Do NOT assume they own it; do NOT assume they don't.
	-- Cache the last known state and retry later.
end
```

### Receipt Logging

Log every purchase for customer support and debugging:

```luau
-- Inside ProcessReceipt, after granting
print(`[Receipt] Player={receiptInfo.PlayerId} Product={receiptInfo.ProductId} PurchaseId={receiptInfo.PurchaseId} CurrencySpent={receiptInfo.CurrencySpent} PlaceId={receiptInfo.PlaceIdWherePurchased}`)
```

Keep a DataStore or external log of all purchases so you can:
- Investigate "I paid but didn't get my item" support tickets
- Track conversion metrics
- Identify unusual purchase patterns (potential fraud or exploits)

### Test Purchases in Studio

- In Roblox Studio, `ProcessReceipt` will fire with test data.
- `UserOwnsGamePassAsync` returns false in Studio for passes the Studio user does not own.
- Use Studio's "Test" tab to simulate purchases.
- Always test the full flow: prompt, purchase, grant, rejoin-and-re-grant, and the failure path.

### Natural Purchase Prompt Placement

**Good placements:**
- In a dedicated shop GUI the player opens voluntarily
- Contextually, when the player encounters a locked feature ("This area is VIP-only. Unlock VIP?")
- After the player has played for several minutes and understands the game's value

**Bad placements:**
- Immediately on join before the player has loaded
- Every 30 seconds via popup
- Blocking the screen during active gameplay

---

## Anti-Patterns

### Client-Side Purchase Granting (Exploitable)

```luau
-- BAD: Never do this
-- LocalScript
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, id, purchased)
	if purchased then
		player.Character.Humanoid.WalkSpeed = 50 -- exploiter can fire this event
	end
end)
```

Exploiters can fire `RemoteEvent`s and manipulate client-side logic. Always grant on the server.

### Improper ProcessReceipt Handling

```luau
-- BAD: Returns PurchaseGranted without actually granting
MarketplaceService.ProcessReceipt = function(receiptInfo)
	-- "I'll grant it later"
	return Enum.ProductPurchaseDecision.PurchaseGranted -- Player never gets their item
end
```

```luau
-- BAD: No error handling, can silently fail
MarketplaceService.ProcessReceipt = function(receiptInfo)
	local player = Players:GetPlayerByUserId(receiptInfo.PlayerId)
	player.leaderstats.Coins.Value += 100 -- crashes if player left or leaderstats missing
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
```

```luau
-- BAD: No idempotency check, causes duplicates on retry
MarketplaceService.ProcessReceipt = function(receiptInfo)
	local player = Players:GetPlayerByUserId(receiptInfo.PlayerId)
	if player then
		player.leaderstats.Coins.Value += 100
	end
	return Enum.ProductPurchaseDecision.PurchaseGranted -- Roblox won't retry, but if
	-- you returned NotProcessedYet when the player was absent and PurchaseGranted
	-- here, the player gets double coins if there's no receipt dedup.
end
```

### Aggressive Popup Spam

Prompting purchases repeatedly annoys players and violates Roblox UX guidelines. A player who closes a prompt does not want to see it again immediately. Implement cooldowns:

```luau
-- Minimum 60-second cooldown between prompts of the same type
local lastPromptTime: { [number]: number } = {}

local function safePrompt(player: Player, productId: number)
	local key = player.UserId
	local now = os.time()

	if lastPromptTime[key] and now - lastPromptTime[key] < 60 then
		return -- too soon, skip
	end

	lastPromptTime[key] = now
	MarketplaceService:PromptProductPurchase(player, productId)
end
```

### Misleading Descriptions

Do not describe a GamePass as "2x Everything" if it only doubles coins and not XP. Do not show a product giving 1,000 coins in the icon but actually grant 100. Roblox can remove misleading assets, and players will leave negative reviews.

### Hiding Costs

Never make the total cost of engagement unclear. If your game has a "Battle Pass" that requires buying 10 tiers at 50 Robux each, make the full 500 Robux cost visible upfront rather than drip-feeding 50 Robux prompts.
