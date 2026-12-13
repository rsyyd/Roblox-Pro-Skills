<!-- origin: legacy-lessons -->
# Game Project Template: Manual Setup

> Manual scaffolding in Studio without MCP, plus extension points.
> Verify against current docs before relying on details.

## Manual Setup Instructions

For developers working directly in Roblox Studio without MCP:

### Step 1: Create Folder Structure

1. In the **Explorer** panel, right-click each service and select **Insert Object > Folder**:
   - `ServerStorage` > Add folder named `Modules`
   - `ServerStorage` > Add folder named `Assets`
   - `ReplicatedStorage` > Add folder named `Shared`
   - `ReplicatedStorage` > Add folder named `Remotes`
   - `ReplicatedStorage` > Add folder named `Assets`
   - `Workspace` > Add folder named `Map`

2. In `StarterGui`, insert a **ScreenGui** named `MainGui`. Set `ResetOnSpawn = false`.

### Step 2: Create Shared Modules

1. In `ReplicatedStorage/Shared`, insert a **ModuleScript** named `Constants`.
   - Paste the **Constants** code from the Core Modules section above.

2. In `ReplicatedStorage/Shared`, insert a **ModuleScript** named `Types`.
   - Paste the **Types** code from the Core Modules section above.

### Step 3: Create Server Modules

1. In `ServerStorage/Modules`, insert a **ModuleScript** named `ItemDefinitions`.
   - Paste the **ItemDefinitions** code from the Core Modules section above.

2. In `ServerScriptService`, insert a **ModuleScript** named `DataManager`.
   - Paste the **DataManager** code (the MCP version without `--!strict` annotations if your Studio does not support them).

3. In `ServerScriptService`, insert a **ModuleScript** named `RemoteHandler`.
   - Paste the **RemoteHandler** code.

### Step 4: Create the Game Manager (Entry Point)

1. In `ServerScriptService`, insert a **Script** named `GameManager`.
   - Paste the **GameManager** code. This is the only server Script -- it bootstraps everything else.

### Step 5: Create the Client Controller

1. In `StarterPlayer > StarterPlayerScripts`, insert a **LocalScript** named `ClientController`.
   - Paste the **ClientController** code.

### Step 6: Enable API Services

1. Go to **Game Settings > Security**.
2. Enable **Allow Studio Access to API Services** (required for DataStore testing in Studio).

### Step 7: Test

1. Press **Play** in Studio.
2. Check the **Output** panel for initialization messages:
   - `[GameManager] Initializing...`
   - `[DataManager] Initialized`
   - `[RemoteHandler] Initialized`
   - `[GameManager] Game loop started`
   - `[DataManager] Loaded data for [YourName]`
   - `[ClientController] Client systems initialized`

### Step 8: Apply a Genre Template

With the scaffold in place, apply a genre template (simulator, tycoon, obby, etc.) to add game-specific systems on top of this foundation.

---

## Extension Points

Genre templates extend this scaffold at these specific points:

| Extension Point | Where | What to Add |
|-----------------|-------|-------------|
| Profile template fields | `DataManager` PROFILE_TEMPLATE | Genre-specific player data (e.g., pets, rebirth count, quest state) |
| Constants | `Constants.luau` | Genre-specific values (round times, spawn rates, upgrade costs) |
| Types | `Types.luau` | Genre-specific type definitions |
| Item definitions | `ItemDefinitions.luau` | Genre-specific items, tools, pets, upgrades |
| Remote registrations | After `RemoteHandler.init()` in GameManager | Genre-specific remotes with validators |
| Game loop logic | `RunService.Heartbeat` in GameManager | Round management, spawners, world simulation |
| Client input bindings | `onInputBegan` in ClientController | Genre-specific keybinds and interactions |
| UI wiring | `initializeUI` in ClientController | Genre-specific HUD elements and menus |
| Character setup | `onCharacterAdded` in ClientController | Genre-specific per-spawn logic |
