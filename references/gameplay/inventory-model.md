<!-- origin: legacy-lessons -->
# Gameplay: Inventory Model

> Item data model and inventory storage design (server-owned state, replicated views).
> Verify against current docs before relying on details.

## Overview

Inventory systems manage the lifecycle of items a player owns, equips, trades, and consumes. Load and initialize the inventory system when:

- **Building inventory UI** -- The player opens their backpack, equipment screen, or any item management interface.
- **Items and equipment** -- The player picks up loot, equips gear, or consumes items during gameplay.
- **Trading** -- Two players negotiate and swap items in a secure, server-validated transaction.
- **Shops and stores** -- The player buys from or sells to NPC vendors.

The core principle is **server authority**: the server owns all inventory state, and the client is only a rendering layer. Every mutation flows through the server, which validates ownership, capacity, and legality before committing changes.

---

## Item Data Architecture

### Item Definitions (Shared Schema)

Item definitions are static, read-only templates that describe what an item *is*. Store them in a shared `ModuleScript` inside `ReplicatedStorage` so both server and client can reference them without duplication.

```luau
-- ReplicatedStorage/Shared/ItemDefinitions.luau
local ItemDefinitions = {
    [1001] = {
        Id = 1001,
        Name = "Iron Sword",
        Description = "A sturdy blade forged from iron.",
        Rarity = "Common",
        Category = "Weapon",
        Stats = { Attack = 10, Speed = 1.2 },
        Icon = "rbxassetid://123456789",
        Stackable = false,
        MaxStack = 1,
    },
    [1002] = {
        Id = 1002,
        Name = "Health Potion",
        Description = "Restores 50 HP.",
        Rarity = "Common",
        Category = "Consumable",
        Stats = { HealAmount = 50 },
        Icon = "rbxassetid://123456790",
        Stackable = true,
        MaxStack = 99,
    },
    [2001] = {
        Id = 2001,
        Name = "Dragon Helmet",
        Description = "Helm forged from dragon scales.",
        Rarity = "Legendary",
        Category = "Helmet",
        Stats = { Defense = 45, FireResist = 20 },
        Icon = "rbxassetid://123456791",
        Stackable = false,
        MaxStack = 1,
    },
    [2002] = {
        Id = 2002,
        Name = "Leather Boots",
        Description = "Light boots that increase movement speed.",
        Rarity = "Uncommon",
        Category = "Boots",
        Stats = { Defense = 5, Speed = 1.5 },
        Icon = "rbxassetid://123456792",
        Stackable = false,
        MaxStack = 1,
    },
}

return ItemDefinitions
```

### Item Instances (Player-Specific Data)

An item instance is a player's copy of an item. It references the definition by `itemId` and stores instance-specific data like quantity, durability, or enchantments. Never duplicate the full definition into instance data.

```luau
type ItemInstance = {
    itemId: number,        -- references ItemDefinitions[1001]
    quantity: number,      -- always 1 for non-stackable
    metadata: {
        durability: number?,   -- instance-specific
        enchantments: { string },
        uuid: string,          -- unique instance identifier for trading/logging
    },
}

-- Example value stored in a player's inventory slot
local exampleInstance: ItemInstance = {
    itemId = 1001,
    quantity = 1,
    metadata = {
        durability = 85,
        enchantments = { "Sharpness II" },
        uuid = "a1b2c3d4",
    },
}
```

Key rules:
- `itemId` is the only link to the definition. All display data (name, icon, stats) comes from `ItemDefinitions[itemId]`.
- `metadata` holds mutable, instance-specific state.
- Generate a `uuid` for non-stackable items so individual copies are distinguishable (critical for trading and logging).

---

## Inventory Storage

### Server-Side Inventory Table

The server maintains each player's inventory as a Luau table. Two common layouts exist and can be combined.

**Slot-based (fixed slots):**

Used for equipment where each slot has a specific purpose. Slots are keyed by name.

```luau
local equipment = {
    Weapon = nil,       -- one item instance or nil
    Helmet = nil,
    Armor = nil,
    Boots = nil,
    Accessory1 = nil,
    Accessory2 = nil,
}
```

**List-based (dynamic backpack):**

Used for general inventory where items fill sequential slots up to a capacity limit.

```luau
local backpack = {
    -- [slotIndex] = itemInstance
    [1] = { itemId = 1002, quantity = 10, metadata = {} },
    [2] = { itemId = 1001, quantity = 1, metadata = { durability = 100, uuid = "x1y2" } },
    -- slots 3..maxSlots are nil (empty)
}
```

### Capacity and Overflow

```luau
local MAX_BACKPACK_SLOTS = 30

local function getUsedSlotCount(backpack: { [number]: any }): number
    local count = 0
    for _ in backpack do
        count += 1
    end
    return count
end

local function hasSpace(backpack: { [number]: any }): boolean
    return getUsedSlotCount(backpack) < MAX_BACKPACK_SLOTS
end
```

Overflow handling strategies:
- **Reject** -- Refuse the action and notify the player ("Inventory full").
- **Mailbox / overflow stash** -- Store overflow items in a secondary collection the player can retrieve later.
- **Drop to ground** -- Spawn the item in the world near the player (risky if other players can loot it).

Always check capacity *before* committing an add operation. Never silently discard items.

---
