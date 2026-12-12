# Rig: Remote Auth Pipeline

<!-- origin: authored -->
<!-- confidence: pattern is standard and stable; the module below is hand-written, review against current docs -->

A rig is a mandatory implementation shape, not advice. Any remote handler that a client can reach
must pass through this pipeline before it mutates server state.

## Why this rig exists

Every client-reachable remote is an HTTP endpoint run by an anonymous stranger. The three failure
classes this rig blocks, in order of how often they ship:

1. **No schema check** — attacker sends a string where a number is expected, or NaN, or 1e308.
2. **No state check** — action is valid in general but not *now* (dead, wrong zone, no item, on cooldown).
3. **No rate limit** — action is valid but repeated 5000x/frame.

## The pipeline

Every `OnServerEvent` / `OnServerInvoke` handler runs these stages in order. A stage that fails
returns a rejection (or drops silently for noisy channels) — it never errors the handler, because
attacker input must not produce server exceptions.

| # | Stage | Question it answers | Typical failure it blocks |
|---|---|---|---|
| 1 | Contract | Is the argument shape known and fixed? | Extra/fewer args, wrong arity |
| 2 | Type & range | Is every value the right type, finite, in range? | `"1"`, NaN, `math.huge`, negative ids |
| 3 | Rate limit | Is this player allowed to call *this often*? | Flooding, macro spam, remote DoS |
| 4 | State | Can the player act *right now*? | Acting while dead, trading while in round |
| 5 | Ownership | Does the player own/control the target? | Acting on someone else's items |
| 6 | Server recompute | Can the outcome be derived server-side? | Trusting client damage/position/reward |
| 7 | Mutate & reply | Apply state change, then confirm | Partial writes, double-apply |

Stage 6 is the security-critical one: the client sends **intent** ("I used skill 2 aiming at this
direction"), never **results** ("I dealt 50 damage", "I earned 100 coins"). If a number in the
request influences economy, damage, or progression, recompute it on the server from trusted state.

## RemoteGuard module

Drop-in helpers for stages 1–3. Server-only; parent under `ServerScriptService/Modules` or
`ServerStorage/Modules`.

```luau
--!strict
-- ServerScriptService/Modules/RemoteGuard.luau
-- Argument validation and per-player rate limiting for remote handlers.

export type SchemaField =
	{ kind: "number", min: number, max: number, int: boolean? }
	| { kind: "string", maxLen: number }
	| { kind: "enum", values: { string } }
	| { kind: "instance", className: string }
	| { kind: "player" }
	| { kind: "vector", maxLen: number }

export type Schema = { { name: string, field: SchemaField } }

local Players = game:GetService("Players")

local RemoteGuard = {}

local function finite(n: number): boolean
	return n == n and n > -math.huge and n < math.huge -- n == n rejects NaN
end

-- Stage 1 + 2: contract, type, range, finiteness. Returns ok + coerced value.
function RemoteGuard.checkField(field: SchemaField, value: unknown): (boolean, unknown)
	if field.kind == "number" then
		if typeof(value) ~= "number" then
			return false, nil
		end
		if not finite(value) or value < field.min or value > field.max then
			return false, nil
		end
		if field.int and value % 1 ~= 0 then
			return false, nil
		end
		return true, value
	elseif field.kind == "string" then
		if typeof(value) ~= "string" or #value > field.maxLen then
			return false, nil
		end
		return true, value
	elseif field.kind == "enum" then
		if typeof(value) ~= "string" then
			return false, nil
		end
		for _, v in field.values do
			if v == value then
				return true, value
			end
		end
		return false, nil
	elseif field.kind == "instance" then
		if typeof(value) ~= "Instance" or not value:IsA(field.className) then
			return false, nil
		end
		-- Instance references are spoofable only up to real instances; the caller
		-- must still run stage 5 (ownership) on the returned instance.
		return true, value
	elseif field.kind == "player" then
		if typeof(value) ~= "Instance" or not value:IsA("Player") then
			return false, nil
		end
		return true, value
	elseif field.kind == "vector" then
		if typeof(value) ~= "Vector3" or value.Magnitude > field.maxLen then
			return false, nil
		end
		if not (finite(value.X) and finite(value.Y) and finite(value.Z)) then
			return false, nil
		end
		return true, value
	end
	return false, nil
end

-- Validates (args...) against a schema. Returns ok + validated table, or false.
function RemoteGuard.validate(schema: Schema, ...: unknown): (boolean, { [string]: unknown }?)
	local values: { [string]: unknown } = {}
	local args = { ... }
	if #args ~= #schema then
		return false, nil
	end
	for i, spec in schema do
		local value = args[i]
		local ok, checked = RemoteGuard.checkField(spec.field, value)
		if not ok then
			return false, nil
		end
		values[spec.name] = checked
	end
	return true, values
end

-- Stage 3: token-bucket rate limiter. Burst of `capacity`, sustained `refillPerSecond`.
export type Limiter = { capacity: number, refillPerSecond: number }
local buckets: { [Player]: { [string]: { tokens: number, last: number } } } = {}

Players.PlayerRemoving:Connect(function(player)
	buckets[player] = nil
end)

function RemoteGuard.allowed(player: Player, channel: string, limiter: Limiter): boolean
	local playerBuckets = buckets[player]
	if not playerBuckets then
		playerBuckets = {}
		buckets[player] = playerBuckets
	end
	local bucket = playerBuckets[channel]
	local now = os.clock()
	if not bucket then
		bucket = { tokens = limiter.capacity, last = now }
		playerBuckets[channel] = bucket
	end
	bucket.tokens = math.min(limiter.capacity, bucket.tokens + (now - bucket.last) * limiter.refillPerSecond)
	bucket.last = now
	if bucket.tokens >= 1 then
		bucket.tokens -= 1
		return true
	end
	return false
end

return RemoteGuard
```

## Wiring example

```luau
--!strict
-- ServerScriptService/Skills.server.luau
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RemoteGuard = require(game.ServerScriptService.Modules.RemoteGuard)

local useSkill = ReplicatedStorage.Remotes.UseSkill :: RemoteEvent

local skillSchema: RemoteGuard.Schema = {
	{ name = "skillId", field = { kind = "enum", values = { "dash", "heal", "shield" } } },
	{ name = "aim", field = { kind = "vector", maxLen = 1 } },
}

useSkill.OnServerEvent:Connect(function(player: Player, skillId: unknown, aim: unknown)
	if not RemoteGuard.allowed(player, "UseSkill", { capacity = 6, refillPerSecond = 12 }) then
		return -- drop silently: high-noise channel
	end
	local ok, values = RemoteGuard.validate(skillSchema, skillId, aim)
	if not ok or values == nil then
		return
	end
	-- Stage 4: state
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return
	end
	-- Stage 5/6: cooldowns, costs, and effects are read from server state, never from the request.
	-- ... SkillService:use(player, values.skillId, values.aim :: Vector3)
end)
```

## Attack cases the handler must survive

Use this as the self-check for any handler built with the rig. If a case breaks the handler, the
rig is wired wrong, not the concept.

| Case | Input | Expected |
|---|---|---|
| Arity | `UseSkill:FireServer()` | Dropped |
| Type swap | `UseSkill:FireServer(1, "dash")` | Dropped |
| NaN aim | `UseSkill:FireServer("dash", Vector3.new(0/0, 0, 0))` | Dropped |
| Huge vector | `UseSkill:FireServer("dash", Vector3.new(1e9, 0, 0))` | Dropped (maxLen) |
| Unknown enum | `UseSkill:FireServer("godmode", zero)` | Dropped |
| Flood | 60 calls in one frame | First 6 in the burst pass, rest dropped |
| Spoofed target | `Instance` the player does not own | Passes stage 1–2, rejected at stage 5 |
| Result payload | `("damage", 500)` style requests | Never accepted: schema only carries intent |

## When to deviate

- `UnreliableRemoteEvent` for high-frequency cosmetic state: keep stages 1–2, use a cheaper limiter,
  and make loss harmless by design.
- Server→client events need none of this — clients are untrusted for *writes*, not reads.

## Verification

- Static: handler code review against the attack-case table.
- Dynamic: fire each attack case from a test LocalScript in Studio (`tests` via the Studio bridge
  when available; see `references/studio/bridge-tools.md`) and confirm no server output error and no
  state change.

Related: `references/security/remote-validation.md`, `references/security/rate-limiting.md`,
`references/security/server-authoritative-design.md`, `workflows/audit-project.md`.
