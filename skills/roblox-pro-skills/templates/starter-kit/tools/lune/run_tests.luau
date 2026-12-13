--[[
	run_tests.luau: offline unit tests for the PURE game modules (economy, simulation, formatting...).

		lune run tools/lune/run_tests        (from the project root)

	Exit code 0 = all passed, 1 = something failed. Every file in tools/lune/tests/ named test_*.luau returns
	function(T, Shared) where T is a tiny assert library and Shared is src/shared as the game sees it
	(require modules with Shim.require(Shared.Economy.Costs)).
]]

local fs = require("@lune/fs")
local process = require("@lune/process")
local Shim = require("./shim")

local Shared = Shim.shared()

local passed, failed = 0, 0
local T = { Shim = Shim }

function T.check(condition: any, message: string?)
	if not condition then
		error(message or "check failed", 2)
	end
end

function T.eq(actual: any, expected: any)
	if actual ~= expected then
		error(string.format("expected %s, got %s", tostring(expected), tostring(actual)), 2)
	end
end

function T.near(actual: number, expected: number, tolerance: number?)
	if math.abs(actual - expected) > (tolerance or 1e-6) then
		error(string.format("expected ~%s, got %s", tostring(expected), tostring(actual)), 2)
	end
end

function T.test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		passed += 1
		print("  PASS  " .. name)
	else
		failed += 1
		print("  FAIL  " .. name .. "\n        " .. tostring(err))
	end
end

-- 1. Every .luau file must compile (catches syntax errors in Roblox-only code too).
print("Syntax check")
T.test("all src/ and tools/ files compile", function()
	local files = Shim.listLuau("src")
	Shim.listLuau("tools", files)
	local bad = {}
	for _, path in files do
		local ok, err = Shim.compileFile(path)
		if not ok then
			table.insert(bad, path .. ": " .. tostring(err))
		end
	end
	T.check(#bad == 0, table.concat(bad, "\n"))
end)

-- 2. Test suites.
local names = fs.readDir("tools/lune/tests")
table.sort(names)
for _, name in names do
	if string.match(name, "^test_.+%.luau$") then
		print(name)
		local suite = require("./tests/" .. string.sub(name, 1, -6))
		suite(T, Shared)
	end
end

print(string.format("\n%d passed, %d failed", passed, failed))
if failed > 0 then
	process.exit(1)
end
