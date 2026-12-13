<!-- origin: legacy-lessons -->
# Troubleshooting: Sharp Edges Low

> Low-severity footguns and the severity summary table.
> Verify against current docs before relying on details.

> **Currency note:** this file came in from the older lesson library and has not been re-verified against the 2026 API. Treat engine facts as leads to confirm in the Creator docs; the patterns and failure modes are the durable part.

## SE-10 | Low | Deprecated wait()/spawn()/delay()

### Description

The legacy global functions `wait()`, `spawn()`, and `delay()` have been deprecated in favor
of the `task` library. The old functions have significant problems:

- `wait()` has a **minimum yield of ~0.03 seconds** regardless of the argument. `wait(0)` does
  not resume next frame — it waits at least 1-2 frames.
- `spawn()` defers execution to a **later resumption cycle** with unpredictable timing, and
  errors in spawned threads are swallowed silently.
- `delay()` has the same timing imprecision as `wait()`, compounding the delay.

The `task` library replacements are faster, more predictable, and produce proper error
tracebacks.

### Symptoms

- Timers are consistently slightly off (animations feel "sluggish").
- `wait(0)` does not resume immediately as expected.
- Errors inside `spawn()` callbacks silently disappear, making debugging painful.
- Legacy code that "mostly works" but has subtle timing bugs.

### Solution

Replace all legacy calls with their `task` equivalents:

| Legacy       | Replacement        | Behavior                                       |
|--------------|--------------------|-------------------------------------------------|
| `wait(n)`    | `task.wait(n)`     | Resumes after `n` seconds (min 1 frame)         |
| `spawn(fn)`  | `task.spawn(fn)`   | Runs immediately on a new thread                |
| `delay(n,fn)`| `task.delay(n,fn)` | Runs `fn` after `n` seconds on a new thread     |
| —            | `task.defer(fn)`   | Runs next resumption cycle (replaces `spawn`)    |
| —            | `task.cancel(th)`  | Cancels a thread created by task.delay/defer     |

### Code Example

```luau
-- DEPRECATED (do not use)
-- wait(1)
-- spawn(function() doWork() end)
-- delay(5, function() cleanup() end)

-- CORRECT: task library equivalents
task.wait(1) -- Yields for exactly 1 second (or the closest frame boundary)

task.spawn(function()
    -- Runs IMMEDIATELY on a new thread
    -- Errors properly propagate to the output
    doExpensiveWork()
end)

task.delay(5, function()
    -- Runs after exactly 5 seconds
    performCleanup()
end)

-- task.defer: runs on the NEXT resumption cycle (useful when you need to yield
-- the current thread briefly but resume ASAP)
task.defer(function()
    -- Runs next cycle — equivalent to the old spawn() timing
    -- but with proper error handling
    initializeSystem()
end)

-- task.cancel: cancel a deferred or delayed thread
local delayedThread = task.delay(10, function()
    print("This will never print if cancelled")
end)

-- Cancel it before it fires
task.cancel(delayedThread)

-- Practical example: countdown timer
local function startCountdown(seconds: number, onTick: (remaining: number) -> ())
    return task.spawn(function()
        for i = seconds, 1, -1 do
            onTick(i)
            task.wait(1) -- Precise 1-second intervals
        end
        onTick(0)
    end)
end

local countdownThread = startCountdown(10, function(remaining)
    print("Time left:", remaining)
end)

-- Can cancel the countdown early if needed
-- task.cancel(countdownThread)
```

---

## SE-12 | Low | String Patterns vs Regex

### Description

Luau uses **Lua string patterns**, not regular expressions. Developers coming from
JavaScript, Python, or other languages instinctively write `\d`, `\w`, `\s`, etc. These
do not work in Luau. Luau patterns use `%` as the escape character instead of `\`, and
the character classes have different names.

Additionally, Luau patterns lack many regex features: no alternation (`|`), no non-greedy
quantifiers (`*?`), no lookahead/lookbehind, and no capture groups with quantifiers.

### Symptoms

- `string.match(str, "\\d+")` returns `nil` when you expect digits.
- Pattern matches silently fail (no error, just no match).
- Developers waste time debugging "broken" patterns that are actually just wrong syntax.
- Overly complex workarounds for things regex handles in one line.

### Solution

Learn the Luau pattern equivalents. Here is the mapping:

| Regex  | Luau Pattern | Meaning                        |
|--------|-------------|--------------------------------|
| `\d`   | `%d`        | Digit (0-9)                    |
| `\D`   | `%D`        | Non-digit                      |
| `\w`   | `%w`        | Alphanumeric (letter or digit) |
| `\W`   | `%W`        | Non-alphanumeric               |
| `\s`   | `%s`        | Whitespace                     |
| `\S`   | `%S`        | Non-whitespace                 |
| `\b`   | No direct equivalent | Word boundary          |
| `.`    | `.`         | Any character (same)           |
| `\.`   | `%.`        | Literal dot                    |
| `[a-z]`| `%l`        | Lowercase letter               |
| `[A-Z]`| `%u`        | Uppercase letter               |
| `[a-zA-Z]` | `%a`   | Any letter                     |
| `*?`   | `-`         | Lazy/non-greedy match          |
| `\(`   | `%(`        | Literal parenthesis            |

### Code Example

```luau
local testString = "Player_123 scored 456 points on 2026-03-04!"

-- WRONG (regex habits):
-- string.match(testString, "\\d+")     -- Returns nil, not "123"
-- string.match(testString, "\\w+")     -- Returns nil
-- string.match(testString, "[\\d-]+")  -- Returns nil

-- CORRECT (Luau patterns):

-- Extract first number
local firstNumber = string.match(testString, "%d+")
print(firstNumber) -- "123"

-- Extract all numbers
for num in string.gmatch(testString, "%d+") do
    print("Found number:", num) -- "123", "456", "2026", "03", "04"
end

-- Extract a date pattern (YYYY-MM-DD)
local year, month, day = string.match(testString, "(%d+)-(%d+)-(%d+)")
print(year, month, day) -- "2026", "03", "04"

-- Extract a word (alphanumeric sequence)
local firstWord = string.match(testString, "%a+")
print(firstWord) -- "Player"

-- Match the player name format "Player_NNN"
local playerName = string.match(testString, "%a+_%d+")
print(playerName) -- "Player_123"

-- Lazy (non-greedy) match: use `-` instead of `*?`
local htmlish = "<tag>content</tag>"
local greedy = string.match(htmlish, "<(.+)>")      -- "tag>content</tag" (greedy)
local lazy = string.match(htmlish, "<(.-)>")         -- "tag" (non-greedy)
print("Greedy:", greedy)
print("Lazy:", lazy)

-- Escaping special characters: use % not \
local version = "v2.5.1"
local major, minor, patch = string.match(version, "v(%d+)%.(%d+)%.(%d+)")
print(major, minor, patch) -- "2", "5", "1"

-- Common gotcha: matching a literal percent sign requires %%
local discount = "Save 20% today!"
local pct = string.match(discount, "(%d+)%%")
print(pct) -- "20"
```

---

## Quick Reference: Severity at a Glance

```text
CRITICAL (fix before shipping):
  SE-1  DataStore session locking        → Use ProfileService
  SE-2  Client-side currency             → Server-authoritative only
  SE-3  ProcessReceipt order             → Grant THEN PurchaseGranted

HIGH (fix in current sprint):
  SE-4  Undisconnected events            → Trove/Maid pattern
  SE-5  RemoteEvent flooding             → Per-player rate limiter
  SE-6  BindToClose 30s timeout          → Parallel saves with task.spawn

MEDIUM (fix before scale):
  SE-7  Mobile part count                → StreamingEnabled + <10K parts
  SE-8  Yielding in module require       → Init/Start lifecycle pattern
  SE-9  Table # with nil gaps            → table.remove or explicit length
  SE-11 Infinite yield WaitForChild      → Always pass timeout parameter

LOW (fix when convenient):
  SE-10 Deprecated wait/spawn/delay      → task.wait/spawn/delay
  SE-12 String patterns vs regex         → %d not \d, % not \
```
