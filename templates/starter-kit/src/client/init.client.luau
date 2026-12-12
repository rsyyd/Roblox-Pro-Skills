--[[
	Client entry point. Every ModuleScript in Controllers/ and UI/ may expose init() and start(), exactly like
	the server services (see src/server/init.server.luau). Controllers load first, then UI.
]]

local function collect(folder: Instance, out: { any })
	local modules = {}
	for _, module in folder:GetChildren() do
		if module:IsA("ModuleScript") then
			table.insert(modules, module)
		end
	end
	table.sort(modules, function(a, b)
		return a.Name < b.Name
	end)
	for _, module in modules do
		local ok, result = pcall(require, module)
		if ok then
			table.insert(out, { name = module.Name, module = result })
		else
			warn(("[Client] %s failed to load: %s"):format(module.Name, tostring(result)))
		end
	end
end

local loaded = {}
collect(script:WaitForChild("Controllers"), loaded)
collect(script:WaitForChild("UI"), loaded)

for _, entry in loaded do
	if type(entry.module) == "table" and type(entry.module.init) == "function" then
		local ok, err = pcall(entry.module.init)
		if not ok then
			warn(("[Client] %s.init failed: %s"):format(entry.name, tostring(err)))
		end
	end
end
for _, entry in loaded do
	if type(entry.module) == "table" and type(entry.module.start) == "function" then
		task.spawn(function()
			local ok, err = pcall(entry.module.start)
			if not ok then
				warn(("[Client] %s.start failed: %s"):format(entry.name, tostring(err)))
			end
		end)
	end
end
