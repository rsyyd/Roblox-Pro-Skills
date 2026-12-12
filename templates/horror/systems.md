<!-- origin: legacy-lessons -->
# Horror: Systems

> Horror core systems: stamina, flashlight, monster AI, objectives.
> Verify against current docs before relying on details.

## Contents

- [Core Systems](#core-systems)
  - [3.1 Atmosphere System](#31-atmosphere-system)
  - [3.2 Monster/Enemy AI State Machine](#32-monsterenemy-ai-state-machine)
  - [3.3 Event Sequencer](#33-event-sequencer)
  - [3.4 Jumpscare System](#34-jumpscare-system)
  - [3.5 Flashlight System](#35-flashlight-system)
  - [3.6 Door/Key System](#36-doorkey-system)

---

## Core Systems

### 3.1 Atmosphere System

Dynamically controls Lighting properties to shift mood between safe and dangerous states. Uses TweenService for smooth transitions.

```luau
-- AtmosphereController.luau (StarterPlayerScripts)

local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local AtmosphereController = {}

-- Preset definitions for different mood states
local PRESETS = {
	Safe = {
		Ambient = Color3.fromRGB(80, 80, 90),
		OutdoorAmbient = Color3.fromRGB(80, 80, 90),
		Brightness = 1.2,
		FogEnd = 500,
		FogColor = Color3.fromRGB(30, 30, 40),
		ColorCorrection = {
			Brightness = 0,
			Contrast = 0.05,
			Saturation = -0.1,
			TintColor = Color3.fromRGB(255, 245, 240),
		},
		Atmosphere = {
			Density = 0.15,
			Offset = 0,
			Color = Color3.fromRGB(60, 60, 70),
			Decay = Color3.fromRGB(40, 40, 50),
			Glare = 0,
			Haze = 2,
		},
	},

	Uneasy = {
		Ambient = Color3.fromRGB(40, 40, 55),
		OutdoorAmbient = Color3.fromRGB(40, 40, 55),
		Brightness = 0.6,
		FogEnd = 250,
		FogColor = Color3.fromRGB(15, 15, 25),
		ColorCorrection = {
			Brightness = -0.05,
			Contrast = 0.15,
			Saturation = -0.3,
			TintColor = Color3.fromRGB(220, 220, 240),
		},
		Atmosphere = {
			Density = 0.25,
			Offset = 0,
			Color = Color3.fromRGB(40, 40, 55),
			Decay = Color3.fromRGB(25, 25, 35),
			Glare = 0,
			Haze = 4,
		},
	},

	Danger = {
		Ambient = Color3.fromRGB(15, 10, 20),
		OutdoorAmbient = Color3.fromRGB(15, 10, 20),
		Brightness = 0.1,
		FogEnd = 80,
		FogColor = Color3.fromRGB(5, 5, 10),
		ColorCorrection = {
			Brightness = -0.12,
			Contrast = 0.3,
			Saturation = -0.5,
			TintColor = Color3.fromRGB(200, 180, 200),
		},
		Atmosphere = {
			Density = 0.45,
			Offset = 0,
			Color = Color3.fromRGB(20, 15, 25),
			Decay = Color3.fromRGB(10, 10, 15),
			Glare = 0,
			Haze = 8,
		},
	},

	Panic = {
		Ambient = Color3.fromRGB(5, 0, 0),
		OutdoorAmbient = Color3.fromRGB(5, 0, 0),
		Brightness = 0.02,
		FogEnd = 40,
		FogColor = Color3.fromRGB(2, 0, 0),
		ColorCorrection = {
			Brightness = -0.2,
			Contrast = 0.4,
			Saturation = -0.7,
			TintColor = Color3.fromRGB(180, 140, 140),
		},
		Atmosphere = {
			Density = 0.6,
			Offset = 0,
			Color = Color3.fromRGB(10, 5, 5),
			Decay = Color3.fromRGB(5, 0, 0),
			Glare = 0,
			Haze = 10,
		},
	},
}

local DEFAULT_TWEEN_DURATION = 3.0
local activeTweens: { Tween } = {}
local colorCorrection: ColorCorrectionEffect? = nil
local atmosphereInstance: Atmosphere? = nil
local currentPreset: string = "Safe"

-- Initialize or find existing post-processing instances
function AtmosphereController.Init()
	-- ColorCorrectionEffect
	colorCorrection = Lighting:FindFirstChildOfClass("ColorCorrectionEffect")
	if not colorCorrection then
		colorCorrection = Instance.new("ColorCorrectionEffect")
		colorCorrection.Name = "HorrorColorCorrection"
		colorCorrection.Parent = Lighting
	end

	-- Atmosphere instance
	atmosphereInstance = Lighting:FindFirstChildOfClass("Atmosphere")
	if not atmosphereInstance then
		atmosphereInstance = Instance.new("Atmosphere")
		atmosphereInstance.Name = "HorrorAtmosphere"
		atmosphereInstance.Parent = Lighting
	end

	-- Apply safe preset immediately on load
	AtmosphereController.SetPreset("Safe", 0)
end

-- Cancel all active tweens to avoid conflicts
local function cancelActiveTweens()
	for _, tween in activeTweens do
		tween:Cancel()
	end
	table.clear(activeTweens)
end

-- Tween a single instance's properties
local function tweenProperties(instance: Instance, properties: { [string]: any }, duration: number)
	local tweenInfo = TweenInfo.new(duration, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local tween = TweenService:Create(instance, tweenInfo, properties)
	table.insert(activeTweens, tween)
	tween:Play()
end

-- Transition to a named preset over a given duration
function AtmosphereController.SetPreset(presetName: string, duration: number?)
	local preset = PRESETS[presetName]
	if not preset then
		warn(`[Atmosphere] Unknown preset: {presetName}`)
		return
	end

	local tweenDuration = duration or DEFAULT_TWEEN_DURATION
	cancelActiveTweens()
	currentPreset = presetName

	-- Tween Lighting properties
	tweenProperties(Lighting, {
		Ambient = preset.Ambient,
		OutdoorAmbient = preset.OutdoorAmbient,
		Brightness = preset.Brightness,
		FogEnd = preset.FogEnd,
		FogColor = preset.FogColor,
	}, tweenDuration)

	-- Tween ColorCorrection
	if colorCorrection then
		tweenProperties(colorCorrection, {
			Brightness = preset.ColorCorrection.Brightness,
			Contrast = preset.ColorCorrection.Contrast,
			Saturation = preset.ColorCorrection.Saturation,
			TintColor = preset.ColorCorrection.TintColor,
		}, tweenDuration)
	end

	-- Tween Atmosphere instance
	if atmosphereInstance then
		tweenProperties(atmosphereInstance, {
			Density = preset.Atmosphere.Density,
			Offset = preset.Atmosphere.Offset,
			Color = preset.Atmosphere.Color,
			Decay = preset.Atmosphere.Decay,
			Glare = preset.Atmosphere.Glare,
			Haze = preset.Atmosphere.Haze,
		}, tweenDuration)
	end
end

-- Get the current active preset name
function AtmosphereController.GetCurrentPreset(): string
	return currentPreset
end

-- Flicker effect: rapid toggling between two presets
function AtmosphereController.Flicker(flickerCount: number, intervalSeconds: number)
	task.spawn(function()
		local originalPreset = currentPreset
		for i = 1, flickerCount do
			AtmosphereController.SetPreset("Panic", 0.05)
			task.wait(intervalSeconds * 0.3)
			AtmosphereController.SetPreset(originalPreset, 0.05)
			task.wait(intervalSeconds * 0.7)
		end
	end)
end

-- Listen for server-driven atmosphere changes
function AtmosphereController.ConnectRemotes()
	local remotes = ReplicatedStorage:WaitForChild("HorrorShared"):WaitForChild("Remotes")
	local atmosphereRemote = remotes:WaitForChild("AtmosphereRemote") :: RemoteEvent

	atmosphereRemote.OnClientEvent:Connect(function(presetName: string, duration: number?)
		AtmosphereController.SetPreset(presetName, duration)
	end)
end

return AtmosphereController
```

### 3.2 Monster/Enemy AI State Machine

Server-authoritative enemy AI using a finite state machine with five states: Dormant, Patrol, Alert, Chase, and Kill.

```luau
-- MonsterAI.luau (ServerScriptService)

local Players = game:GetService("Players")
local PathfindingService = game:GetService("PathfindingService")
local RunService = game:GetService("RunService")

local MonsterAI = {}
MonsterAI.__index = MonsterAI

export type MonsterState = "Dormant" | "Patrol" | "Alert" | "Chase" | "Kill"

export type MonsterConfig = {
	PatrolSpeed: number,        -- Studs/sec during patrol (e.g. 10)
	ChaseSpeed: number,         -- Must exceed player WalkSpeed (e.g. 22, player is 16)
	SightRange: number,         -- Max raycast distance in studs (e.g. 60)
	SightAngle: number,         -- Field of view half-angle in degrees (e.g. 55)
	HearingRange: number,       -- Distance to detect running players (e.g. 30)
	AlertDuration: number,      -- Seconds spent investigating before returning (e.g. 8)
	SearchTimeout: number,      -- How long to search a hiding spot before giving up (e.g. 12)
	KillRange: number,          -- Distance to trigger kill (e.g. 5)
	PatrolWaypoints: { Vector3 },
}

local DEFAULT_CONFIG: MonsterConfig = {
	PatrolSpeed = 10,
	ChaseSpeed = 22,
	SightRange = 60,
	SightAngle = 55,
	HearingRange = 30,
	AlertDuration = 8,
	SearchTimeout = 12,
	KillRange = 5,
	PatrolWaypoints = {},
}

-- Hiding spots tagged with CollectionService tag "HidingSpot"
local CollectionService = game:GetService("CollectionService")

function MonsterAI.new(model: Model, config: MonsterConfig?)
	local self = setmetatable({}, MonsterAI)

	self.Model = model
	self.Humanoid = model:FindFirstChildOfClass("Humanoid") :: Humanoid
	self.RootPart = model:FindFirstChild("HumanoidRootPart") :: BasePart
	self.Config = config or DEFAULT_CONFIG
	self.State = "Dormant" :: MonsterState
	self.Target = nil :: Player?
	self.LastKnownPosition = nil :: Vector3?
	self.AlertTimer = 0
	self.SearchTimer = 0
	self.CurrentWaypointIndex = 1
	self.Active = false
	self.Path = PathfindingService:CreatePath({
		AgentRadius = 3,
		AgentHeight = 6,
		AgentCanJump = false,
		AgentCanClimb = false,
	})

	return self
end

-- Activate the monster AI loop
function MonsterAI:Start()
	self.Active = true
	self:SetState("Patrol")

	task.spawn(function()
		while self.Active do
			self:Update()
			task.wait(0.1) -- 10 Hz tick rate for AI
		end
	end)
end

-- Deactivate the monster
function MonsterAI:Stop()
	self.Active = false
	self.Humanoid.WalkSpeed = 0
end

-- Transition to a new state
function MonsterAI:SetState(newState: MonsterState)
	if self.State == newState then
		return
	end

	local oldState = self.State
	self.State = newState

	-- State entry logic
	if newState == "Dormant" then
		self.Humanoid.WalkSpeed = 0
		self.Target = nil
	elseif newState == "Patrol" then
		self.Humanoid.WalkSpeed = self.Config.PatrolSpeed
		self.Target = nil
		self.AlertTimer = 0
	elseif newState == "Alert" then
		self.Humanoid.WalkSpeed = self.Config.PatrolSpeed * 0.7
		self.AlertTimer = self.Config.AlertDuration
	elseif newState == "Chase" then
		self.Humanoid.WalkSpeed = self.Config.ChaseSpeed
	elseif newState == "Kill" then
		self.Humanoid.WalkSpeed = 0
	end

	-- Fire event for client-side reactions (animation, sound, atmosphere)
	local remotes = game.ReplicatedStorage:FindFirstChild("HorrorShared")
	if remotes then
		local monsterRemote = remotes.Remotes:FindFirstChild("MonsterRemote") :: RemoteEvent?
		if monsterRemote then
			monsterRemote:FireAllClients(self.Model.Name, newState, oldState)
		end
	end
end

-- Main update tick dispatches to per-state handlers
function MonsterAI:Update()
	local handler = self["_Update_" .. self.State]
	if handler then
		handler(self)
	end
end

-- DORMANT: Do nothing. Activated externally by EventSequencer.
function MonsterAI:_Update_Dormant()
	-- No-op. Awaiting activation trigger.
end

-- PATROL: Follow waypoints, scan for players.
function MonsterAI:_Update_Patrol()
	local waypoints = self.Config.PatrolWaypoints
	if #waypoints == 0 then
		return
	end

	-- Move toward current waypoint
	local targetWaypoint = waypoints[self.CurrentWaypointIndex]
	local distToWaypoint = (self.RootPart.Position - targetWaypoint).Magnitude

	if distToWaypoint < 5 then
		self.CurrentWaypointIndex = (self.CurrentWaypointIndex % #waypoints) + 1
		targetWaypoint = waypoints[self.CurrentWaypointIndex]
	end

	self:NavigateTo(targetWaypoint)

	-- Check for visible or audible players
	local detectedPlayer = self:DetectPlayer()
	if detectedPlayer then
		self.Target = detectedPlayer
		self.LastKnownPosition = self:GetPlayerPosition(detectedPlayer)
		self:SetState("Chase")
	end
end

-- ALERT: Investigate last known position, then return to patrol.
function MonsterAI:_Update_Alert()
	self.AlertTimer -= 0.1

	if self.LastKnownPosition then
		local dist = (self.RootPart.Position - self.LastKnownPosition).Magnitude
		if dist < 5 then
			self.LastKnownPosition = nil -- Reached investigation point
		else
			self:NavigateTo(self.LastKnownPosition)
		end
	end

	-- Check if player is visible again during search
	local detectedPlayer = self:DetectPlayer()
	if detectedPlayer then
		self.Target = detectedPlayer
		self.LastKnownPosition = self:GetPlayerPosition(detectedPlayer)
		self:SetState("Chase")
		return
	end

	-- Give up after alert duration expires
	if self.AlertTimer <= 0 then
		self:SetState("Patrol")
	end
end

-- CHASE: Pursue target. If target hides, switch to searching. If lost, go to Alert.
function MonsterAI:_Update_Chase()
	if not self.Target or not self.Target.Character then
		self:SetState("Alert")
		return
	end

	local playerPos = self:GetPlayerPosition(self.Target)
	if not playerPos then
		self:SetState("Alert")
		return
	end

	-- Check if player is in a hiding spot
	if self:IsPlayerHiding(self.Target) then
		self.LastKnownPosition = playerPos
		self.SearchTimer = self.Config.SearchTimeout
		self:SearchHidingSpots()
		return
	end

	-- Check kill range
	local distToPlayer = (self.RootPart.Position - playerPos).Magnitude
	if distToPlayer <= self.Config.KillRange then
		self:SetState("Kill")
		self:ExecuteKill(self.Target)
		return
	end

	-- Check if we still have line of sight
	if self:HasLineOfSight(playerPos) then
		self.LastKnownPosition = playerPos
		self:NavigateTo(playerPos)
	else
		-- Lost sight — go to last known position
		self.LastKnownPosition = playerPos
		self:SetState("Alert")
	end
end

-- KILL: Execute kill sequence on the target player.
function MonsterAI:_Update_Kill()
	-- Kill state is handled by ExecuteKill; after a delay, return to Patrol.
end

-- Execute the kill: trigger jumpscare, then respawn the player
function MonsterAI:ExecuteKill(player: Player)
	local remotes = game.ReplicatedStorage:FindFirstChild("HorrorShared")
	if remotes then
		local jumpscareRemote = remotes.Remotes:FindFirstChild("JumpscareRemote") :: RemoteEvent?
		if jumpscareRemote then
			jumpscareRemote:FireClient(player, self.Model.Name)
		end
	end

	-- Wait for jumpscare to play, then kill
	task.delay(1.5, function()
		local character = player.Character
		if character then
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			if humanoid then
				humanoid.Health = 0
			end
		end

		-- Return to patrol after kill
		task.delay(2, function()
			self:SetState("Patrol")
		end)
	end)
end

-- Navigate to a world position using PathfindingService
function MonsterAI:NavigateTo(position: Vector3)
	local success, errorMessage = pcall(function()
		self.Path:ComputeAsync(self.RootPart.Position, position)
	end)

	if success and self.Path.Status == Enum.PathStatus.Success then
		local waypoints = self.Path:GetWaypoints()
		for _, waypoint in waypoints do
			if not self.Active then
				break
			end
			self.Humanoid:MoveTo(waypoint.Position)
			local reached = self.Humanoid.MoveToFinished:Wait()
			if not reached then
				break
			end
		end
	else
		-- Fallback: move directly toward position
		self.Humanoid:MoveTo(position)
	end
end

-- Detect nearest visible or audible player
function MonsterAI:DetectPlayer(): Player?
	local nearest: Player? = nil
	local nearestDist = math.huge

	for _, player in Players:GetPlayers() do
		local playerPos = self:GetPlayerPosition(player)
		if not playerPos then
			continue
		end

		-- Skip players who are hiding
		if self:IsPlayerHiding(player) then
			continue
		end

		local dist = (self.RootPart.Position - playerPos).Magnitude

		-- Check hearing range (running players are louder)
		local isRunning = self:IsPlayerRunning(player)
		local effectiveHearingRange = if isRunning then self.Config.HearingRange * 1.5 else self.Config.HearingRange

		local detected = false

		if dist <= effectiveHearingRange then
			detected = true
		elseif dist <= self.Config.SightRange and self:IsInFieldOfView(playerPos) and self:HasLineOfSight(playerPos) then
			detected = true
		end

		if detected and dist < nearestDist then
			nearest = player
			nearestDist = dist
		end
	end

	return nearest
end

-- Raycast-based line of sight check
function MonsterAI:HasLineOfSight(targetPosition: Vector3): boolean
	local origin = self.RootPart.Position + Vector3.new(0, 2, 0) -- Eye height
	local direction = targetPosition - origin

	local rayParams = RaycastParams.new()
	rayParams.FilterDescendantsInstances = { self.Model }
	rayParams.FilterType = Enum.RaycastFilterType.Exclude

	local result = workspace:Raycast(origin, direction, rayParams)

	if not result then
		return true -- Nothing blocking, target is in open air
	end

	-- Check if the hit part belongs to a player character
	local hitModel = result.Instance:FindFirstAncestorOfClass("Model")
	if hitModel then
		local hitPlayer = Players:GetPlayerFromCharacter(hitModel)
		if hitPlayer then
			return true -- Hit the player, so we have line of sight
		end
	end

	return false
end

-- Check if target is within the monster's field of view cone
function MonsterAI:IsInFieldOfView(targetPosition: Vector3): boolean
	local toTarget = (targetPosition - self.RootPart.Position).Unit
	local forward = self.RootPart.CFrame.LookVector
	local dotProduct = forward:Dot(toTarget)
	local angleRad = math.acos(math.clamp(dotProduct, -1, 1))
	local angleDeg = math.deg(angleRad)

	return angleDeg <= self.Config.SightAngle
end

-- Check if a player is inside a hiding spot
function MonsterAI:IsPlayerHiding(player: Player): boolean
	local character = player.Character
	if not character then
		return false
	end

	local playerRoot = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not playerRoot then
		return false
	end

	for _, spot in CollectionService:GetTagged("HidingSpot") do
		if spot:IsA("BasePart") then
			local dist = (playerRoot.Position - spot.Position).Magnitude
			if dist < 6 then
				return true
			end
		end
	end

	return false
end

-- Search nearby hiding spots when a player disappears
function MonsterAI:SearchHidingSpots()
	task.spawn(function()
		local hidingSpots = CollectionService:GetTagged("HidingSpot")
		local nearbySpots: { BasePart } = {}

		for _, spot in hidingSpots do
			if spot:IsA("BasePart") then
				local dist = (self.RootPart.Position - spot.Position).Magnitude
				if dist < 40 then
					table.insert(nearbySpots, spot)
				end
			end
		end

		-- Visit each nearby hiding spot
		for _, spot in nearbySpots do
			if not self.Active or self.SearchTimer <= 0 then
				break
			end

			self:NavigateTo(spot.Position)
			task.wait(2) -- Pause at each spot
			self.SearchTimer -= 2

			-- Check if the player is still hiding here
			if self.Target and not self:IsPlayerHiding(self.Target) then
				-- Player left hiding — resume chase
				self:SetState("Chase")
				return
			end
		end

		-- Gave up searching — return to patrol
		self:SetState("Patrol")
	end)
end

-- Helper: get a player's HumanoidRootPart position
function MonsterAI:GetPlayerPosition(player: Player): Vector3?
	local character = player.Character
	if not character then
		return nil
	end

	local rootPart = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not rootPart then
		return nil
	end

	return rootPart.Position
end

-- Helper: check if a player is sprinting
function MonsterAI:IsPlayerRunning(player: Player): boolean
	local character = player.Character
	if not character then
		return false
	end

	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return false
	end

	return humanoid.MoveDirection.Magnitude > 0.5 and humanoid.WalkSpeed > 16
end

return MonsterAI
```

### 3.3 Event Sequencer

Triggers scripted horror events based on player proximity or game progress. Events include light flickers, door slams, shadow appearances, and environmental changes.

```luau
-- EventSequencer.luau (ServerScriptService)

local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")

local EventSequencer = {}
EventSequencer.__index = EventSequencer

export type EventAction = {
	Type: "Flicker" | "DoorSlam" | "ShadowAppear" | "SoundPlay" | "AtmosphereChange" | "Custom",
	Delay: number,          -- Seconds to wait before executing this action
	Target: string?,        -- Name/tag of the target object
	Params: { [string]: any }?,
}

export type EventTrigger = {
	Name: string,
	TriggerPart: BasePart,          -- Invisible part the player must enter
	TriggerOnce: boolean,           -- If true, only fires the first time
	Actions: { EventAction },
	Fired: boolean,
}

function EventSequencer.new()
	local self = setmetatable({}, EventSequencer)
	self.Triggers = {} :: { EventTrigger }
	self.Connections = {} :: { RBXScriptConnection }
	return self
end

-- Register all parts tagged "HorrorTrigger" in the workspace
function EventSequencer:Init()
	for _, part in CollectionService:GetTagged("HorrorTrigger") do
		if part:IsA("BasePart") then
			self:RegisterTrigger(part)
		end
	end
end

-- Create a trigger from a tagged part. Configuration is read from Attributes.
function EventSequencer:RegisterTrigger(part: BasePart)
	local actionsModule = part:FindFirstChild("Actions") :: ModuleScript?
	if not actionsModule then
		warn(`[EventSequencer] Trigger "{part.Name}" has no Actions ModuleScript`)
		return
	end

	local actions = require(actionsModule) :: { EventAction }

	local trigger: EventTrigger = {
		Name = part.Name,
		TriggerPart = part,
		TriggerOnce = part:GetAttribute("TriggerOnce") or true,
		Actions = actions,
		Fired = false,
	}

	table.insert(self.Triggers, trigger)

	-- Connect touch detection
	local connection = part.Touched:Connect(function(hit: BasePart)
		local character = hit:FindFirstAncestorOfClass("Model")
		if not character then
			return
		end

		local player = Players:GetPlayerFromCharacter(character)
		if not player then
			return
		end

		if trigger.Fired and trigger.TriggerOnce then
			return
		end

		trigger.Fired = true
		self:ExecuteSequence(trigger, player)
	end)

	table.insert(self.Connections, connection)
end

-- Execute a sequence of actions with delays
function EventSequencer:ExecuteSequence(trigger: EventTrigger, triggeringPlayer: Player)
	task.spawn(function()
		for _, action in trigger.Actions do
			task.wait(action.Delay)
			self:ExecuteAction(action, triggeringPlayer)
		end
	end)
end

-- Dispatch an individual action
function EventSequencer:ExecuteAction(action: EventAction, player: Player)
	if action.Type == "Flicker" then
		self:DoFlicker(action, player)
	elseif action.Type == "DoorSlam" then
		self:DoDoorSlam(action)
	elseif action.Type == "ShadowAppear" then
		self:DoShadowAppear(action, player)
	elseif action.Type == "SoundPlay" then
		self:DoSoundPlay(action, player)
	elseif action.Type == "AtmosphereChange" then
		self:DoAtmosphereChange(action)
	elseif action.Type == "Custom" then
		self:DoCustom(action, player)
	end
end

function EventSequencer:DoFlicker(action: EventAction, player: Player)
	local remotes = game.ReplicatedStorage.HorrorShared.Remotes
	local atmosphereRemote = remotes:FindFirstChild("AtmosphereRemote") :: RemoteEvent?
	if not atmosphereRemote then
		return
	end

	local count = if action.Params then (action.Params.Count or 5) else 5
	local interval = if action.Params then (action.Params.Interval or 0.15) else 0.15

	-- Flicker is client-side; fire to the triggering player or all players
	for i = 1, count do
		atmosphereRemote:FireClient(player, "Panic", 0.05)
		task.wait(interval * 0.3)
		atmosphereRemote:FireClient(player, "Uneasy", 0.05)
		task.wait(interval * 0.7)
	end
end

function EventSequencer:DoDoorSlam(action: EventAction)
	local targetName = action.Target
	if not targetName then
		return
	end

	local doors = CollectionService:GetTagged(targetName)
	for _, door in doors do
		if door:IsA("Model") and door:FindFirstChild("DoorPart") then
			local hinge = door:FindFirstChild("HingeConstraint")
			if hinge and hinge:IsA("HingeConstraint") then
				hinge.AngularVelocity = 15
				task.delay(0.5, function()
					hinge.AngularVelocity = 0
				end)
			end
		end
	end
end

function EventSequencer:DoShadowAppear(action: EventAction, player: Player)
	local shadowTemplate = game.ReplicatedStorage:FindFirstChild("ShadowFigure")
	if not shadowTemplate then
		return
	end

	local character = player.Character
	if not character or not character:FindFirstChild("HumanoidRootPart") then
		return
	end

	local playerPos = character.HumanoidRootPart.Position
	local lookDir = character.HumanoidRootPart.CFrame.LookVector
	local spawnPos = playerPos + lookDir * (action.Params and action.Params.Distance or 30)

	local shadow = shadowTemplate:Clone()
	shadow:PivotTo(CFrame.new(spawnPos, playerPos))
	shadow.Parent = workspace

	local duration = action.Params and action.Params.Duration or 3
	task.delay(duration, function()
		shadow:Destroy()
	end)
end

function EventSequencer:DoSoundPlay(action: EventAction, player: Player)
	if not action.Params or not action.Params.SoundId then
		return
	end

	local sound = Instance.new("Sound")
	sound.SoundId = action.Params.SoundId
	sound.Volume = action.Params.Volume or 1
	sound.PlayOnRemove = false

	local character = player.Character
	if character and character:FindFirstChild("HumanoidRootPart") then
		sound.Parent = character.HumanoidRootPart
	else
		sound.Parent = workspace
	end

	sound:Play()
	sound.Ended:Once(function()
		sound:Destroy()
	end)
end

function EventSequencer:DoAtmosphereChange(action: EventAction)
	local remotes = game.ReplicatedStorage.HorrorShared.Remotes
	local atmosphereRemote = remotes:FindFirstChild("AtmosphereRemote") :: RemoteEvent?
	if not atmosphereRemote then
		return
	end

	local preset = action.Params and action.Params.Preset or "Danger"
	local duration = action.Params and action.Params.Duration or 3
	atmosphereRemote:FireAllClients(preset, duration)
end

function EventSequencer:DoCustom(action: EventAction, player: Player)
	if action.Params and action.Params.Callback then
		local callbackModule = game.ServerScriptService:FindFirstChild(action.Params.Callback)
		if callbackModule and callbackModule:IsA("ModuleScript") then
			local callback = require(callbackModule)
			if typeof(callback) == "function" then
				callback(player, action.Params)
			end
		end
	end
end

-- Cleanup
function EventSequencer:Destroy()
	for _, conn in self.Connections do
		conn:Disconnect()
	end
	table.clear(self.Connections)
	table.clear(self.Triggers)
end

return EventSequencer
```
