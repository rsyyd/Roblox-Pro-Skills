--[[
	ClientState: the client's read-only copy of its profile (sent by the server's DataService) plus a signal.

		ClientState.profile                 -- nil until the first profile arrives
		ClientState.changed.Event:Connect(fn)  -- fn(profile) every time the server sends an update
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Net = require(ReplicatedStorage:WaitForChild("Shared").Net)

local ClientState = {}

ClientState.profile = nil :: { [string]: any }?
ClientState.changed = Instance.new("BindableEvent")

function ClientState.init()
	Net.event("Profile").OnClientEvent:Connect(function(profile)
		ClientState.profile = profile
		ClientState.changed:Fire(profile)
	end)
end

return ClientState
