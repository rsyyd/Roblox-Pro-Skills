--[[
	Net: named RemoteEvents / RemoteFunctions in ReplicatedStorage.Remotes, created by the server on demand.

		-- server
		Net.event("Launch").OnServerEvent:Connect(function(player, releaseTime) ... end)
		Net.fn("BuyUpgrade").OnServerInvoke = function(player, id) ... end
		-- client
		Net.event("Launch"):FireServer(workspace:GetServerTimeNow())
		local ok = Net.fn("BuyUpgrade"):InvokeServer("Speed")

	RULE: the client only ever says WHAT the player did (pressed, released, wants to buy X). The server decides
	what that is worth (power, coins, price) and validates everything (rate limits, ownership, money).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local IS_SERVER = RunService:IsServer()
local Net = {}

local function folder(): Folder
	local existing = ReplicatedStorage:FindFirstChild("Remotes")
	if existing then
		return existing :: Folder
	end
	if IS_SERVER then
		local created = Instance.new("Folder")
		created.Name = "Remotes"
		created.Parent = ReplicatedStorage
		return created
	end
	return ReplicatedStorage:WaitForChild("Remotes") :: Folder
end

local function get(name: string, className: string): Instance
	local parent = folder()
	local remote = parent:FindFirstChild(name)
	if remote then
		return remote
	end
	if IS_SERVER then
		remote = Instance.new(className)
		remote.Name = name
		remote.Parent = parent
		return remote
	end
	return parent:WaitForChild(name)
end

function Net.event(name: string): RemoteEvent
	return get(name, "RemoteEvent") :: RemoteEvent
end

function Net.fn(name: string): RemoteFunction
	return get(name, "RemoteFunction") :: RemoteFunction
end

return Net
