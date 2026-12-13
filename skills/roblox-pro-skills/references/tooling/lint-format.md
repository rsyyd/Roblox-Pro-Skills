<!-- origin: legacy-lessons -->
# Tooling: Lint Format

> Selene lint config and StyLua formatting rules.
> Verify against current docs before relying on details.

## Selene — Luau Linter

Selene is a static analysis tool for Lua and Luau. It catches bugs, style issues, and potential errors before runtime.

### Installation

```bash
aftman add Kampfkarren/selene
# or
cargo install selene
```

### selene.toml — Complete Example

```toml
std = "roblox"

[rules]
# Error-level rules (will fail CI)
unused_variable = "warn"
shadowing = "warn"
unscoped_variables = "deny"
incorrect_standard_library_use = "warn"
divide_by_zero = "warn"
undefined_variable = "deny"
deprecated = "warn"
global_usage = "warn"
if_same_then_else = "warn"
ifs_same_cond = "warn"
multiple_statements = "warn"
parenthese_conditions = "warn"
type_check_inside_call = "warn"
mismatched_arg_count = "warn"
empty_if = "warn"
empty_loop = "warn"
almost_swapped = "warn"
bad_string_escape = "deny"
compare_nan = "deny"
constant_table_comparison = "warn"
high_cyclomatic_complexity = "warn"
manual_table_clone = "warn"
mixed_table = "warn"
must_use = "warn"
roblox_incorrect_color3_new_bounds = "warn"
roblox_incorrect_roact_usage = "warn"
roblox_suspicious_udim2_new = "warn"
suspicious_reverse_loop = "warn"

[config]
high_cyclomatic_complexity = { maximum_complexity = 20 }
```

### Standard Library

The `std = "roblox"` setting tells Selene about all Roblox globals (`game`, `workspace`, `Instance`, etc.). Without it, every Roblox API call would trigger `undefined_variable`.

To generate a more precise standard library from your project's types:

```bash
selene generate-roblox-std
```

This creates a `roblox.yml` file with up-to-date API definitions.

### Common Commands

```bash
# Lint the entire src directory
selene src/

# Lint with specific config
selene --config selene.toml src/

# Generate Roblox standard library
selene generate-roblox-std

# Quiet output (only errors)
selene src/ --display-style quiet
```

### Inline Suppression

```luau
-- selene: allow(unused_variable)
local temporaryDebugValue = 42

local function example()
    -- selene: allow(shadowing)
    local x = 10
end
```

---

## StyLua — Luau Formatter

StyLua is an opinionated code formatter for Lua and Luau, inspired by Prettier.

### Installation

```bash
aftman add JohnnyMorganz/StyLua
# or
cargo install stylua
```

### stylua.toml — Complete Example

```toml
column_width = 120
line_endings = "Unix"
indent_type = "Tabs"
indent_width = 4
quote_style = "AutoPreferDouble"
call_parentheses = "Always"
collapse_simple_statement = "Never"

[sort_requires]
enabled = true
```

### Common Commands

```bash
# Format all Luau files in src/
stylua src/

# Check formatting without modifying (for CI)
stylua --check src/

# Format a single file
stylua src/server/PlayerService.luau

# Verify config
stylua --config-path stylua.toml --check src/
```

### VS Code Format-on-Save

Add to your `.vscode/settings.json`:

```json
{
  "[luau]": {
    "editor.defaultFormatter": "JohnnyMorganz.stylua",
    "editor.formatOnSave": true
  }
}
```

### Ignoring Sections

```luau
-- stylua: ignore
local uglyButNecessaryMatrix = {
    { 1, 0, 0, 0 },
    { 0, 1, 0, 0 },
    { 0, 0, 1, 0 },
    { 0, 0, 0, 1 },
}
```

---
