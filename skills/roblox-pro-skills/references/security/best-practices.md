<!-- origin: legacy-lessons -->
# Security: Best Practices

> Security best practices, anti-patterns, and a ship-blocking checklist.
> Verify against current docs before relying on details.

## Best Practices

1. **Validate everything server-side.** Every remote argument, every action, every state change.

2. **Minimize remote surface area.** Fewer remotes means fewer attack vectors. Combine related actions into single remotes with action types when practical.

3. **Use sanity checks liberally.** If a value should be between 1 and 100, check it. If a player should be alive, check it. If an item should exist, check it.

4. **Log suspicious activity.** Do not just silently reject bad requests. Log them with the player name and details. Patterns in logs reveal exploit attempts.

5. **Rate limit everything.** Every remote should have a rate limit. No legitimate player fires 100 requests per second.

6. **Use server-side cooldowns.** Client-side cooldowns are cosmetic. The server must enforce timing.

7. **Session-lock items during transactions.** Prevent duplication by marking items as locked before transferring them.

8. **Separate read and write operations.** Clients can request to see data. Clients can request to perform actions. These should be different remotes with different validation.

9. **Keep server code in ServerScriptService/ServerStorage.** Never let game logic leak to the client.

10. **Test with exploit tools.** Use RemoteSpy on your own game (in Studio or a test place) to see what an exploiter sees. Fire bad data at your remotes and verify they reject it.

---

## Anti-Patterns

### Trusting Client Positions

```luau
-- BAD: Client tells server where they are
MoveRemote.OnServerEvent:Connect(function(player, position)
    player.Character.HumanoidRootPart.CFrame = CFrame.new(position)
end)

-- GOOD: Server reads position from the character directly
-- and validates it against expected movement speed
```

### Client-Side Currency

```luau
-- BAD: Client sends amount to add
AddGoldRemote.OnServerEvent:Connect(function(player, amount)
    player.leaderstats.Gold.Value += amount
end)

-- GOOD: Server determines reward based on game event
local function onEnemyKilled(player, enemyType)
    local reward = EnemyRewards[enemyType]
    if reward then
        player.leaderstats.Gold.Value += reward
    end
end
```

### Unvalidated Remote Arguments

```luau
-- BAD: No validation at all
EquipRemote.OnServerEvent:Connect(function(player, itemName)
    equipItem(player, itemName)
end)

-- GOOD: Full validation chain
EquipRemote.OnServerEvent:Connect(function(player, itemName)
    if typeof(itemName) ~= "string" then return end
    if #itemName > 100 then return end -- sanity check
    if not Validator.playerOwnsItem(player, itemName) then return end
    if not Validator.checkCooldown(player, "Equip", 0.5) then return end
    equipItem(player, itemName)
end)
```

### Exposing Admin Remotes

```luau
-- BAD: Admin remote in ReplicatedStorage with client-side check
-- (exploiter just fires it directly, bypassing the UI check)
AdminKickRemote.OnServerEvent:Connect(function(player, targetName)
    local target = Players:FindFirstChild(targetName)
    if target then
        target:Kick("Kicked by admin")
    end
end)

-- GOOD: Admin remote with server-side authorization
AdminKickRemote.OnServerEvent:Connect(function(player, targetName)
    if not ADMIN_LIST[player.UserId] then
        warn(`[Admin] Unauthorized admin attempt by {player.Name} ({player.UserId})`)
        return
    end
    if typeof(targetName) ~= "string" then return end
    local target = Players:FindFirstChild(targetName)
    if target then
        target:Kick("Kicked by admin")
    end
end)
```

### Security Through Obscurity

```luau
-- BAD: "They'll never guess the remote name"
local remote = Instance.new("RemoteEvent")
remote.Name = "x7f2k9_internal_do_not_use"
remote.Parent = ReplicatedStorage

-- This is not security. RemoteSpy reveals it instantly.
-- The name does not matter. The validation does.
```

---

## Quick Checklist

Before shipping any remote-connected feature, verify:

- [ ] All arguments are type-checked with `typeof()`
- [ ] All numeric values are range-checked (including NaN: `value == value`)
- [ ] A server-side cooldown prevents rapid firing
- [ ] The player is authorized to perform the action
- [ ] The target/object exists before operating on it
- [ ] The server calculates outcomes (damage, rewards, prices) -- never the client
- [ ] No sensitive data is exposed in `ReplicatedStorage` or remote payloads
- [ ] Rate limiting is in place
- [ ] Suspicious activity is logged with player identification
- [ ] Extra arguments beyond the schema are rejected
