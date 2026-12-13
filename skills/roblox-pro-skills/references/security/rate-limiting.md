<!-- origin: legacy-lessons -->
# Security: Rate Limiting

> Token-bucket rate limiting, flood defense, and why obfuscation is not security.
> Verify against current docs before relying on details.

## Rate Limiting Patterns

### Production-Ready Rate Limiter

```luau
-- ServerScriptService/Modules/RateLimiter.luau

local Players = game:GetService("Players")

local RateLimiter = {}

--[[ Configuration per action ]]
export type RateLimitConfig = {
    maxRequests: number,   -- max requests in the window
    windowSeconds: number, -- time window in seconds
    cooldownSeconds: number?, -- optional cooldown after hitting the limit
    kickAfterViolations: number?, -- kick after this many limit hits (nil = never)
    kickMessage: string?,  -- custom kick message
}

--[[ Internal tracking ]]
type PlayerActionData = {
    timestamps: { number },    -- ring buffer of request timestamps
    violations: number,        -- number of times the player hit the limit
    cooldownUntil: number,     -- os.clock() when cooldown expires
}

local tracking: { [Player]: { [string]: PlayerActionData } } = {}

local DEFAULT_KICK_MESSAGE = "Too many requests. Please try again later."

--[[ -----------------------------------------------------------------------
    Core Rate Limiting
----------------------------------------------------------------------- ]]

function RateLimiter.check(player: Player, action: string, config: RateLimitConfig): boolean
    local now = os.clock()

    -- Initialize player tracking
    if not tracking[player] then
        tracking[player] = {}
    end

    local playerActions = tracking[player]

    if not playerActions[action] then
        playerActions[action] = {
            timestamps = {},
            violations = 0,
            cooldownUntil = 0,
        }
    end

    local data = playerActions[action]

    -- Check if player is in cooldown
    if now < data.cooldownUntil then
        return false
    end

    -- Prune timestamps outside the window
    local windowStart = now - config.windowSeconds
    local pruned = {}
    for _, ts in data.timestamps do
        if ts > windowStart then
            table.insert(pruned, ts)
        end
    end
    data.timestamps = pruned

    -- Check if at the limit
    if #data.timestamps >= config.maxRequests then
        data.violations += 1

        -- Apply cooldown if configured
        if config.cooldownSeconds then
            data.cooldownUntil = now + config.cooldownSeconds
        end

        -- Kick for persistent abuse
        if config.kickAfterViolations and data.violations >= config.kickAfterViolations then
            local message = config.kickMessage or DEFAULT_KICK_MESSAGE
            warn(`[RateLimiter] Kicking {player.Name}: {data.violations} violations on "{action}"`)
            task.defer(function()
                player:Kick(message)
            end)
        else
            warn(`[RateLimiter] {player.Name}: rate limited on "{action}" (violation #{data.violations})`)
        end

        return false
    end

    -- Record this request
    table.insert(data.timestamps, now)
    return true
end

--[[ -----------------------------------------------------------------------
    Flood Detection
    Detects rapid-fire requests that exceed a burst threshold.
----------------------------------------------------------------------- ]]

function RateLimiter.checkBurst(player: Player, action: string, maxBurst: number, burstWindowSeconds: number): boolean
    local now = os.clock()

    if not tracking[player] then
        tracking[player] = {}
    end

    local burstAction = action .. "__burst"
    local playerActions = tracking[player]

    if not playerActions[burstAction] then
        playerActions[burstAction] = {
            timestamps = {},
            violations = 0,
            cooldownUntil = 0,
        }
    end

    local data = playerActions[burstAction]

    -- Prune old timestamps
    local windowStart = now - burstWindowSeconds
    local pruned = {}
    for _, ts in data.timestamps do
        if ts > windowStart then
            table.insert(pruned, ts)
        end
    end
    data.timestamps = pruned

    table.insert(data.timestamps, now)

    if #data.timestamps > maxBurst then
        data.violations += 1
        return false
    end

    return true
end

--[[ -----------------------------------------------------------------------
    Convenience: Wrap a RemoteEvent with rate limiting
----------------------------------------------------------------------- ]]

function RateLimiter.wrapRemote(
    remote: RemoteEvent,
    config: RateLimitConfig,
    handler: (player: Player, ...any) -> ()
)
    remote.OnServerEvent:Connect(function(player: Player, ...: any)
        if not RateLimiter.check(player, remote.Name, config) then
            return
        end

        handler(player, ...)
    end)
end

--[[ -----------------------------------------------------------------------
    Cleanup
----------------------------------------------------------------------- ]]

Players.PlayerRemoving:Connect(function(player)
    tracking[player] = nil
end)

return RateLimiter
```

### Using the Rate Limiter

```luau
local RateLimiter = require(ServerScriptService.Modules.RateLimiter)

-- Simple usage: 10 requests per 5 seconds, kick after 3 violations
RateLimiter.wrapRemote(ShootRemote, {
    maxRequests = 10,
    windowSeconds = 5,
    cooldownSeconds = 2,
    kickAfterViolations = 3,
    kickMessage = "Firing too fast. Disconnected.",
}, function(player, ...)
    -- Handle the shoot action (already rate-limited)
    handleShoot(player, ...)
end)

-- Manual usage with burst detection
ChatRemote.OnServerEvent:Connect(function(player, message)
    -- Standard rate limit: 5 messages per 10 seconds
    if not RateLimiter.check(player, "Chat", {
        maxRequests = 5,
        windowSeconds = 10,
        cooldownSeconds = 5,
        kickAfterViolations = 5,
    }) then
        return
    end

    -- Burst detection: no more than 3 messages in 1 second
    if not RateLimiter.checkBurst(player, "Chat", 3, 1) then
        warn(`[Chat] {player.Name}: burst detected`)
        return
    end

    -- Process message
    processChat(player, message)
end)
```

---

## Obfuscation vs Real Security

**Obfuscation is NOT security.** It is a speed bump, not a wall.

| Approach | What it does | Does it work? |
|---|---|---|
| Obfuscating LocalScripts | Makes code harder to read | No. Deobfuscators exist. Determined exploiters will reverse it. |
| Renaming RemoteEvents to random strings | Makes remotes harder to find | No. RemoteSpy shows the calls regardless of the name. |
| Encrypting remote payloads | Makes payloads harder to read | No. The client must have the decryption key, so the exploiter has it too. |
| Hiding remotes in nested folders | Makes remotes harder to browse | No. `game:GetDescendants()` finds everything. |
| Server-side validation | Rejects invalid requests | **Yes.** This is real security. |

The only security that works is **server-side validation**. The client is enemy territory. Any code running on the client is the exploiter's code. Any data sent from the client is the exploiter's data.

Obfuscation can be used as a minor deterrent against casual script kiddies, but it must never be relied upon. If your game breaks when someone reads your client code, your security model is wrong.

---
