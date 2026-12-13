<!-- origin: legacy-lessons -->
# Horror Template: Systems (Interactions)

> Jumpscare, flashlight, and door/key systems for the horror genre template.
> Verify against current docs before relying on details.

## Systems (Interactions)

### 3.4 Jumpscare System

Client-side system that seizes camera control, displays a scare visual, plays a sound stinger, and flashes the screen.

```luau
-- JumpscareController.luau (StarterPlayerScripts)

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local SoundService = game:GetService("SoundService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LocalPlayer = Players.LocalPlayer
local Camera = workspace.CurrentCamera

local JumpscareController = {}

local COOLDOWN_SECONDS = 5
local lastJumpscareTime = 0
local isPlaying = false

-- Configuration per monster type
local JUMPSCARE_DATA: { [string]: { ImageId: string?, ModelName: string?, SoundId: string, Duration: number } } = {
	DefaultMonster = {
		ImageId = nil,
		ModelName = "JumpscareModel_Default",
		SoundId = "rbxassetid://REPLACE_WITH_STINGER_ID",
		Duration = 1.2,
	},
}

function JumpscareController.Init()
	local remotes = ReplicatedStorage:WaitForChild("HorrorShared"):WaitForChild("Remotes")
	local jumpscareRemote = remotes:WaitForChild("JumpscareRemote") :: RemoteEvent

	jumpscareRemote.OnClientEvent:Connect(function(monsterName: string)
		JumpscareController.Play(monsterName)
	end)
end

function JumpscareController.Play(monsterName: string)
	-- Enforce cooldown
	local now = tick()
	if isPlaying or (now - lastJumpscareTime) < COOLDOWN_SECONDS then
		return
	end

	isPlaying = true
	lastJumpscareTime = now

	local data = JUMPSCARE_DATA[monsterName] or JUMPSCARE_DATA.DefaultMonster
	local playerGui = LocalPlayer:WaitForChild("PlayerGui")

	-- 1. Create full-screen overlay
	local screenGui = Instance.new("ScreenGui")
	screenGui.Name = "JumpscareOverlay"
	screenGui.IgnoreGuiInset = true
	screenGui.DisplayOrder = 100

	-- Flash frame (white flash on impact)
	local flashFrame = Instance.new("Frame")
	flashFrame.Name = "Flash"
	flashFrame.Size = UDim2.fromScale(1, 1)
	flashFrame.BackgroundColor3 = Color3.new(1, 1, 1)
	flashFrame.BackgroundTransparency = 1
	flashFrame.ZIndex = 10
	flashFrame.Parent = screenGui

	-- Scare image (if using an image-based jumpscare)
	if data.ImageId then
		local scareImage = Instance.new("ImageLabel")
		scareImage.Name = "ScareImage"
		scareImage.Size = UDim2.fromScale(1, 1)
		scareImage.Image = data.ImageId
		scareImage.ScaleType = Enum.ScaleType.Stretch
		scareImage.BackgroundTransparency = 1
		scareImage.ImageTransparency = 1
		scareImage.ZIndex = 5
		scareImage.Parent = screenGui
	end

	screenGui.Parent = playerGui

	-- 2. Take camera control
	local originalCameraType = Camera.CameraType
	Camera.CameraType = Enum.CameraType.Scriptable

	-- Position camera facing the scare model (if using 3D model)
	local scareModel: Model? = nil
	if data.ModelName then
		local template = ReplicatedStorage:FindFirstChild(data.ModelName)
		if template then
			scareModel = template:Clone()
			local character = LocalPlayer.Character
			if character and character:FindFirstChild("HumanoidRootPart") then
				local rootCF = character.HumanoidRootPart.CFrame
				local spawnCF = rootCF * CFrame.new(0, 0, -4) -- 4 studs in front
				scareModel:PivotTo(spawnCF)
				scareModel.Parent = workspace

				Camera.CFrame = rootCF * CFrame.new(0, 1.5, 0) -- Eye level, looking forward
			end
		end
	end

	-- 3. Play stinger sound at high volume
	local stinger = Instance.new("Sound")
	stinger.SoundId = data.SoundId
	stinger.Volume = 2.5
	stinger.PlaybackSpeed = 1
	stinger.Parent = SoundService
	stinger:Play()

	-- 4. Screen flash
	task.spawn(function()
		local flashIn = TweenService:Create(flashFrame, TweenInfo.new(0.05), { BackgroundTransparency = 0 })
		flashIn:Play()
		flashIn.Completed:Wait()

		local flashOut = TweenService:Create(flashFrame, TweenInfo.new(0.3), { BackgroundTransparency = 1 })
		flashOut:Play()
	end)

	-- 5. Fade in scare image
	if data.ImageId then
		local scareImage = screenGui:FindFirstChild("ScareImage") :: ImageLabel?
		if scareImage then
			local fadeIn = TweenService:Create(scareImage, TweenInfo.new(0.05), { ImageTransparency = 0 })
			fadeIn:Play()
		end
	end

	-- 6. Camera shake during scare
	task.spawn(function()
		local elapsed = 0
		while elapsed < data.Duration do
			local shakeOffset = Vector3.new(
				math.random() * 0.4 - 0.2,
				math.random() * 0.4 - 0.2,
				0
			)
			Camera.CFrame = Camera.CFrame * CFrame.new(shakeOffset)
			local dt = task.wait()
			elapsed += dt
		end
	end)

	-- 7. Wait for duration, then release
	task.wait(data.Duration)

	-- Cleanup
	if scareModel then
		scareModel:Destroy()
	end

	Camera.CameraType = originalCameraType
	stinger:Destroy()
	screenGui:Destroy()

	isPlaying = false
end

return JumpscareController
```

### 3.5 Flashlight System

Toggleable flashlight with battery drain, recharge pickups, and visual feedback.

```luau
-- FlashlightController.luau (StarterPlayerScripts)

local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local CollectionService = game:GetService("CollectionService")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LocalPlayer = Players.LocalPlayer

local FlashlightController = {}

local MAX_BATTERY = 100
local DRAIN_RATE = 2         -- Battery units per second while on
local PICKUP_RECHARGE = 40   -- Battery units restored per pickup
local TOGGLE_KEY = Enum.KeyCode.F

local battery = MAX_BATTERY
local isOn = false
local spotLight: SpotLight? = nil
local pointLight: PointLight? = nil
local lightPart: BasePart? = nil
local heartbeatConnection: RBXScriptConnection? = nil

function FlashlightController.Init()
	-- Wait for character
	local character = LocalPlayer.Character or LocalPlayer.CharacterAdded:Wait()
	FlashlightController.SetupLights(character)

	-- Reconnect on respawn
	LocalPlayer.CharacterAdded:Connect(function(newCharacter)
		FlashlightController.SetupLights(newCharacter)
		battery = MAX_BATTERY
		isOn = false
	end)

	-- Toggle input
	UserInputService.InputBegan:Connect(function(input, gameProcessed)
		if gameProcessed then
			return
		end
		if input.KeyCode == TOGGLE_KEY then
			FlashlightController.Toggle()
		end
	end)

	-- Battery drain loop
	heartbeatConnection = RunService.Heartbeat:Connect(function(dt)
		if isOn then
			battery = math.max(0, battery - DRAIN_RATE * dt)
			if battery <= 0 then
				FlashlightController.TurnOff()
			end
			FlashlightController.UpdateUI()
		end
	end)

	-- Battery pickup detection
	for _, pickup in CollectionService:GetTagged("BatteryPickup") do
		FlashlightController.ConnectPickup(pickup)
	end

	CollectionService:GetInstanceAddedSignal("BatteryPickup"):Connect(function(pickup)
		FlashlightController.ConnectPickup(pickup)
	end)
end

function FlashlightController.SetupLights(character: Model)
	local rootPart = character:WaitForChild("HumanoidRootPart") :: BasePart
	local head = character:WaitForChild("Head") :: BasePart

	-- Clean up existing lights
	if lightPart then
		lightPart:Destroy()
	end

	-- Attach an invisible part to the character for the light source
	lightPart = Instance.new("Part")
	lightPart.Name = "FlashlightMount"
	lightPart.Size = Vector3.new(0.1, 0.1, 0.1)
	lightPart.Transparency = 1
	lightPart.CanCollide = false
	lightPart.Massless = true
	lightPart.Parent = character

	local weld = Instance.new("WeldConstraint")
	weld.Part0 = head
	weld.Part1 = lightPart
	weld.Parent = lightPart
	lightPart.CFrame = head.CFrame * CFrame.new(0, 0, -0.5)

	-- SpotLight: main directional beam
	spotLight = Instance.new("SpotLight")
	spotLight.Brightness = 3
	spotLight.Range = 45
	spotLight.Angle = 40
	spotLight.Face = Enum.NormalId.Front
	spotLight.Color = Color3.fromRGB(255, 245, 220)
	spotLight.Enabled = false
	spotLight.Parent = lightPart

	-- PointLight: subtle ambient glow around the player
	pointLight = Instance.new("PointLight")
	pointLight.Brightness = 0.5
	pointLight.Range = 12
	pointLight.Color = Color3.fromRGB(255, 245, 220)
	pointLight.Enabled = false
	pointLight.Parent = lightPart
end

function FlashlightController.Toggle()
	if isOn then
		FlashlightController.TurnOff()
	else
		FlashlightController.TurnOn()
	end
end

function FlashlightController.TurnOn()
	if battery <= 0 then
		return
	end

	isOn = true
	if spotLight then
		spotLight.Enabled = true
	end
	if pointLight then
		pointLight.Enabled = true
	end
end

function FlashlightController.TurnOff()
	isOn = false
	if spotLight then
		spotLight.Enabled = false
	end
	if pointLight then
		pointLight.Enabled = false
	end
end

function FlashlightController.GetBattery(): number
	return battery
end

function FlashlightController.GetMaxBattery(): number
	return MAX_BATTERY
end

function FlashlightController.IsOn(): boolean
	return isOn
end

function FlashlightController.ConnectPickup(pickup: Instance)
	if not pickup:IsA("BasePart") then
		return
	end

	pickup.Touched:Connect(function(hit)
		local character = hit:FindFirstAncestorOfClass("Model")
		if not character then
			return
		end

		local player = Players:GetPlayerFromCharacter(character)
		if player ~= LocalPlayer then
			return
		end

		battery = math.min(MAX_BATTERY, battery + PICKUP_RECHARGE)
		FlashlightController.UpdateUI()
		pickup:Destroy()
	end)
end

function FlashlightController.UpdateUI()
	local playerGui = LocalPlayer:FindFirstChild("PlayerGui")
	if not playerGui then
		return
	end

	local batteryGui = playerGui:FindFirstChild("BatteryUI")
	if not batteryGui then
		batteryGui = FlashlightController.CreateBatteryUI()
	end

	local fill = batteryGui:FindFirstChild("BatteryFill", true) :: Frame?
	if fill then
		local pct = battery / MAX_BATTERY
		fill.Size = UDim2.new(pct, 0, 1, 0)

		-- Color: green → yellow → red
		if pct > 0.5 then
			fill.BackgroundColor3 = Color3.fromRGB(80, 200, 80)
		elseif pct > 0.2 then
			fill.BackgroundColor3 = Color3.fromRGB(220, 200, 50)
		else
			fill.BackgroundColor3 = Color3.fromRGB(220, 50, 50)
		end
	end
end

function FlashlightController.CreateBatteryUI(): ScreenGui
	local playerGui = LocalPlayer:WaitForChild("PlayerGui")

	local gui = Instance.new("ScreenGui")
	gui.Name = "BatteryUI"
	gui.ResetOnSpawn = false

	local frame = Instance.new("Frame")
	frame.Name = "BatteryFrame"
	frame.Size = UDim2.new(0, 120, 0, 20)
	frame.Position = UDim2.new(0, 20, 1, -40)
	frame.BackgroundColor3 = Color3.fromRGB(30, 30, 30)
	frame.BorderSizePixel = 1
	frame.BorderColor3 = Color3.fromRGB(150, 150, 150)
	frame.Parent = gui

	local fill = Instance.new("Frame")
	fill.Name = "BatteryFill"
	fill.Size = UDim2.new(1, 0, 1, 0)
	fill.BackgroundColor3 = Color3.fromRGB(80, 200, 80)
	fill.BorderSizePixel = 0
	fill.Parent = frame

	gui.Parent = playerGui
	return gui
end

return FlashlightController
```

### 3.6 Door/Key System

Server-authoritative system for locked doors that require key items to open. Tracks per-player key inventory.

```luau
-- DoorKeySystem.luau (ServerScriptService)

local Players = game:GetService("Players")
local CollectionService = game:GetService("CollectionService")

local DoorKeySystem = {}

-- Per-player inventory: { [Player]: { [keyId]: true } }
local playerKeys: { [Player]: { [string]: boolean } } = {}

function DoorKeySystem.Init()
	-- Setup player tracking
	Players.PlayerAdded:Connect(function(player)
		playerKeys[player] = {}
	end)

	Players.PlayerRemoving:Connect(function(player)
		playerKeys[player] = nil
	end)

	-- Initialize existing players
	for _, player in Players:GetPlayers() do
		playerKeys[player] = {}
	end

	-- Connect key pickups
	for _, pickup in CollectionService:GetTagged("KeyPickup") do
		DoorKeySystem.ConnectKeyPickup(pickup)
	end

	CollectionService:GetInstanceAddedSignal("KeyPickup"):Connect(function(pickup)
		DoorKeySystem.ConnectKeyPickup(pickup)
	end)

	-- Connect locked doors
	for _, door in CollectionService:GetTagged("LockedDoor") do
		DoorKeySystem.ConnectLockedDoor(door)
	end
end

function DoorKeySystem.ConnectKeyPickup(pickup: Instance)
	if not pickup:IsA("BasePart") then
		return
	end

	local keyId = pickup:GetAttribute("KeyId") :: string?
	if not keyId then
		warn(`[DoorKeySystem] KeyPickup "{pickup.Name}" missing KeyId attribute`)
		return
	end

	pickup.Touched:Connect(function(hit)
		local character = hit:FindFirstAncestorOfClass("Model")
		if not character then
			return
		end

		local player = Players:GetPlayerFromCharacter(character)
		if not player or not playerKeys[player] then
			return
		end

		if playerKeys[player][keyId] then
			return -- Already has this key
		end

		playerKeys[player][keyId] = true
		pickup:Destroy()

		-- Notify client (for UI/sound feedback)
		local remotes = game.ReplicatedStorage:FindFirstChild("HorrorShared")
		if remotes then
			local keyRemote = remotes.Remotes:FindFirstChild("KeyPickupRemote") :: RemoteEvent?
			if keyRemote then
				keyRemote:FireClient(player, keyId)
			end
		end
	end)
end

function DoorKeySystem.ConnectLockedDoor(door: Instance)
	local promptPart = if door:IsA("Model") then door:FindFirstChild("PromptPart") else door
	if not promptPart or not promptPart:IsA("BasePart") then
		return
	end

	local requiredKeyId = door:GetAttribute("RequiredKeyId") :: string?
	if not requiredKeyId then
		warn(`[DoorKeySystem] LockedDoor "{door.Name}" missing RequiredKeyId attribute`)
		return
	end

	local prompt = Instance.new("ProximityPrompt")
	prompt.ActionText = "Unlock"
	prompt.ObjectText = "Locked Door"
	prompt.HoldDuration = 0.5
	prompt.MaxActivationDistance = 8
	prompt.Parent = promptPart

	local unlocked = false

	prompt.Triggered:Connect(function(player: Player)
		if unlocked then
			return
		end

		if not playerKeys[player] or not playerKeys[player][requiredKeyId] then
			-- Player does not have the key — notify client
			local remotes = game.ReplicatedStorage:FindFirstChild("HorrorShared")
			if remotes then
				local lockRemote = remotes.Remotes:FindFirstChild("DoorLockedRemote") :: RemoteEvent?
				if lockRemote then
					lockRemote:FireClient(player, door.Name, requiredKeyId)
				end
			end
			return
		end

		-- Unlock the door
		unlocked = true
		prompt:Destroy()

		-- Open animation: tween or hinge
		if door:IsA("Model") then
			local doorPart = door:FindFirstChild("DoorPart") :: BasePart?
			if doorPart then
				local TweenService = game:GetService("TweenService")
				local openCF = doorPart.CFrame * CFrame.Angles(0, math.rad(90), 0)
				local tween = TweenService:Create(doorPart, TweenInfo.new(0.8, Enum.EasingStyle.Quad), {
					CFrame = openCF,
				})
				tween:Play()
			end
		end
	end)
end

-- Query: does a player have a specific key?
function DoorKeySystem.PlayerHasKey(player: Player, keyId: string): boolean
	return playerKeys[player] ~= nil and playerKeys[player][keyId] == true
end

-- Grant a key programmatically (e.g., from a puzzle completion)
function DoorKeySystem.GiveKey(player: Player, keyId: string)
	if not playerKeys[player] then
		playerKeys[player] = {}
	end
	playerKeys[player][keyId] = true
end

return DoorKeySystem
```

---
