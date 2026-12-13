--[[
	Server entry point. Every ModuleScript in Services/ is a service:

		local MyService = {}
		function MyService.init() end   -- optional: set things up, no yielding, no other services yet
		function MyService.start() end  -- optional: runs after EVERY service has init()ed
		return MyService

	Order matters only for init(): services listed in FIRST run first (DataService must exist before
	anything reads a profile). Everything else runs alphabetically.
]]

local Services = script:WaitForChild("Services")

local FIRST = { "DataService" }

local ordered = {}
local seen = {}
for _, name in FIRST do
	local module = Services:FindFirstChild(name)
	if module then
		table.insert(ordered, module)
		seen[module] = true
	end
end
local rest = {}
for _, module in Services:GetChildren() do
	if module:IsA("ModuleScript") and not seen[module] then
		table.insert(rest, module)
	end
end
table.sort(rest, function(a, b)
	return a.Name < b.Name
end)
for _, module in rest do
	table.insert(ordered, module)
end

local loaded = {}
for _, module in ordered do
	local ok, service = pcall(require, module)
	if not ok then
		warn(("[Server] %s failed to load: %s"):format(module.Name, tostring(service)))
		continue
	end
	table.insert(loaded, { name = module.Name, service = service })
end

for _, entry in loaded do
	if type(entry.service.init) == "function" then
		local ok, err = pcall(entry.service.init)
		if not ok then
			warn(("[Server] %s.init failed: %s"):format(entry.name, tostring(err)))
		end
	end
end

for _, entry in loaded do
	if type(entry.service.start) == "function" then
		task.spawn(function()
			local ok, err = pcall(entry.service.start)
			if not ok then
				warn(("[Server] %s.start failed: %s"):format(entry.name, tostring(err)))
			end
		end)
	end
end

print(("[Server] %d services running"):format(#loaded))
