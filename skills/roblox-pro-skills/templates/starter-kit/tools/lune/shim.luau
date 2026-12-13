--[[
	shim.luau — lets pure game modules run OUTSIDE Roblox, in Lune (https://lune-org.github.io).

	Game code requires other modules Roblox-style: `require(script.Parent.Config)`. Lune has no `script`, so this
	shim builds fake "instances" that map to files and folders on disk, the same way Rojo maps them:
	  * Folder/            -> an instance with children
	  * Folder/init.luau   -> the folder itself is a ModuleScript (requiring the folder runs init.luau)
	  * Name.luau          -> a ModuleScript child called Name
	  * *.server.luau / *.client.luau are scripts, not modules (listed but cannot be required)

	Usage (run every command from the project root, where rokit.toml lives):
		local Shim = require("./shim")
		local Shared = Shim.root("src/shared", "Shared")
		local RunSim = Shim.require(Shared.Sim.RunSim)

	Each loaded module gets its own `script` global plus a `require` that understands fake instances.
	`task` (Lune's task library) is provided too, so Signal etc. behave like in Roblox.
]]

local fs = require("@lune/fs")
local luau = require("@lune/luau")
local task = require("@lune/task")

local Shim = {}

local FakeInstance = {}
local cache = {} -- path -> module return value
local loading = {} -- path -> true while loading (cycle detection)

local function joinPath(a: string, b: string): string
	return a .. "/" .. b
end

local function isFile(path: string): boolean
	return fs.isFile(path)
end

local function isDir(path: string): boolean
	return fs.isDir(path)
end

-- Creates a fake instance. kind = "dir" | "module" | "script".
local function makeInstance(name: string, path: string, kind: string, parent)
	local inst = {
		__name = name,
		__path = path,
		__kind = kind,
		__parent = parent,
		__children = nil,
	}
	return setmetatable(inst, FakeInstance)
end

local sources = {} -- path -> file text (read up front: Lune's fs calls yield, which is not allowed inside
-- metamethods like __index, and game code often requires lazily from inside __index, e.g. Config)

-- Children of an instance (already scanned).
local function children(inst)
	return rawget(inst, "__children") or {}
end

-- Reads a folder from disk ONCE, recursively: builds all child instances and caches module sources.
local function scan(inst)
	local list = {}
	local dirPath = rawget(inst, "__dirPath")
	if dirPath and isDir(dirPath) then
		local entries = fs.readDir(dirPath)
		table.sort(entries)
		for _, entry in entries do
			local full = joinPath(dirPath, entry)
			if isDir(full) then
				local hasInit = isFile(joinPath(full, "init.luau"))
				local child = makeInstance(
					entry,
					if hasInit then joinPath(full, "init.luau") else full,
					if hasInit then "module" else "dir",
					inst
				)
				rawset(child, "__dirPath", full)
				list[entry] = child
				if hasInit then
					sources[joinPath(full, "init.luau")] = fs.readFile(joinPath(full, "init.luau"))
				end
				scan(child)
			elseif string.sub(entry, -5) == ".luau" and entry ~= "init.luau" then
				local base = string.sub(entry, 1, -6)
				local kind = "module"
				if string.sub(base, -7) == ".server" then
					base = string.sub(base, 1, -8)
					kind = "script"
				elseif string.sub(base, -7) == ".client" then
					base = string.sub(base, 1, -8)
					kind = "script"
				end
				list[base] = makeInstance(base, full, kind, inst)
				rawset(list[base], "__children", {})
				if kind == "module" then
					sources[full] = fs.readFile(full)
				end
			end
		end
	end
	rawset(inst, "__children", list)
end

FakeInstance.__index = function(inst, key)
	if key == "Parent" then
		return rawget(inst, "__parent")
	elseif key == "Name" then
		return rawget(inst, "__name")
	elseif key == "FindFirstChild" then
		return function(self, name)
			return children(self)[name]
		end
	elseif key == "WaitForChild" then
		return function(self, name)
			local child = children(self)[name]
			if child == nil then
				error("[shim] WaitForChild: no child " .. tostring(name) .. " in " .. rawget(self, "__path"), 2)
			end
			return child
		end
	elseif key == "GetChildren" then
		return function(self)
			local out = {}
			for _, child in children(self) do
				table.insert(out, child)
			end
			return out
		end
	elseif key == "IsA" then
		return function(self, className)
			if className == "ModuleScript" then
				return rawget(self, "__kind") == "module"
			elseif className == "Folder" then
				return rawget(self, "__kind") == "dir"
			end
			return className == "Instance"
		end
	elseif key == "GetFullName" then
		return function(self)
			return rawget(self, "__path")
		end
	end
	local child = children(inst)[key]
	if child == nil then
		error(`[shim] {tostring(key)} is not a valid member of {rawget(inst, "__path")}`, 2)
	end
	return child
end
FakeInstance.__tostring = function(inst)
	return rawget(inst, "__name")
end

local shimRequire

-- Loads (once) and returns the module behind a fake instance.
local function loadModule(inst)
	local path = rawget(inst, "__path")
	if rawget(inst, "__kind") ~= "module" then
		error("[shim] cannot require " .. path .. " (not a ModuleScript)", 3)
	end
	if cache[path] ~= nil then
		return cache[path]
	end
	if loading[path] then
		error("[shim] require cycle at " .. path, 3)
	end
	loading[path] = true
	local source = sources[path]
	if source == nil then
		error("[shim] source not scanned: " .. path, 3)
	end
	local bytecode = luau.compile(source)
	local chunk = luau.load(bytecode, {
		debugName = path,
		environment = {
			script = inst,
			require = shimRequire,
			task = task,
		},
	})
	local result = chunk()
	loading[path] = nil
	if result == nil then
		error("[shim] module returned nothing: " .. path, 3)
	end
	cache[path] = result
	return result
end

shimRequire = function(target)
	if type(target) == "table" and getmetatable(target) == FakeInstance then
		return loadModule(target)
	end
	-- Allow Lune built-ins (@lune/...) from inside modules if ever needed.
	return require(target)
end

-- Fake instance for a folder on disk (e.g. Shim.root("src/shared", "Shared")).
function Shim.root(dirPath: string, name: string?)
	if not isDir(dirPath) then
		error("[shim] folder not found: " .. dirPath .. " (run lune from the project root)")
	end
	local hasInit = isFile(joinPath(dirPath, "init.luau"))
	local inst = makeInstance(
		name or dirPath,
		if hasInit then joinPath(dirPath, "init.luau") else dirPath,
		if hasInit then "module" else "dir",
		nil
	)
	rawset(inst, "__dirPath", dirPath)
	if hasInit then
		sources[joinPath(dirPath, "init.luau")] = fs.readFile(joinPath(dirPath, "init.luau"))
	end
	scan(inst)
	return inst
end

Shim.require = shimRequire

-- Lists every .luau file under a folder (recursive), for syntax checks.
function Shim.listLuau(dirPath: string, out: { string }?): { string }
	out = out or {}
	local entries = fs.readDir(dirPath)
	table.sort(entries)
	for _, entry in entries do
		local full = joinPath(dirPath, entry)
		if isDir(full) then
			Shim.listLuau(full, out)
		elseif string.sub(entry, -5) == ".luau" then
			table.insert(out :: { string }, full)
		end
	end
	return out :: { string }
end

-- Compiles a file without running it. Returns ok, error message.
function Shim.compileFile(path: string): (boolean, string?)
	local ok, err = pcall(luau.compile, fs.readFile(path))
	if ok then
		return true, nil
	end
	return false, tostring(err)
end

-- Convenience: the shared folder as the game sees it (ReplicatedStorage.Shared).
function Shim.shared()
	return Shim.root("src/shared", "Shared")
end

return Shim
