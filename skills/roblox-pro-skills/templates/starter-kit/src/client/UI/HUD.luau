--[[
	HUD: a coin counter and one upgrade button, built in code (so the agent can change it and you can diff it).
	Replace with the real HUD. Rules that saved a lot of rework:
	  * Show a control only while it is usable (no launch bar before you pull back, no shop button mid-run).
	  * One clear instruction line at the bottom, context-aware (mouse / touch / gamepad wording).
	  * Test on a PHONE-sized viewport too (Studio > Device emulator): most Roblox players are on mobile.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage:WaitForChild("Shared").Net)
local ClientState = require(script.Parent.Parent.Controllers.ClientState)

local HUD = {}

function HUD.start()
	local gui = Instance.new("ScreenGui")
	gui.Name = "HUD"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = false
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")

	local coins = Instance.new("TextLabel")
	coins.Name = "Coins"
	coins.AnchorPoint = Vector2.new(1, 0)
	coins.Position = UDim2.new(1, -16, 0, 16)
	coins.Size = UDim2.fromOffset(220, 48)
	coins.BackgroundColor3 = Color3.fromRGB(20, 24, 43)
	coins.BackgroundTransparency = 0.2
	coins.TextColor3 = Color3.fromRGB(255, 214, 80)
	coins.Font = Enum.Font.FredokaOne
	coins.TextScaled = true
	coins.Text = "0"
	coins.Parent = gui
	Instance.new("UICorner").Parent = coins

	local buy = Instance.new("TextButton")
	buy.Name = "BuySpeed"
	buy.AnchorPoint = Vector2.new(1, 0)
	buy.Position = UDim2.new(1, -16, 0, 72)
	buy.Size = UDim2.fromOffset(220, 48)
	buy.BackgroundColor3 = Color3.fromRGB(52, 211, 154)
	buy.TextColor3 = Color3.new(1, 1, 1)
	buy.Font = Enum.Font.FredokaOne
	buy.TextScaled = true
	buy.Text = "BUY SPEED"
	buy.Parent = gui
	Instance.new("UICorner").Parent = buy

	buy.Activated:Connect(function()
		local ok, reason = Net.fn("BuyUpgrade"):InvokeServer("Speed")
		if not ok then
			buy.Text = string.upper(reason or "NO")
			task.delay(1, function()
				buy.Text = "BUY SPEED"
			end)
		end
	end)

	local function render(profile)
		coins.Text = "🪙 " .. tostring(profile.coins)
	end
	ClientState.changed.Event:Connect(render)
	if ClientState.profile then
		render(ClientState.profile)
	end
end

return HUD
