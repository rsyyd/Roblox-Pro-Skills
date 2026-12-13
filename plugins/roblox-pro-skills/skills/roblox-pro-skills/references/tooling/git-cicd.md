<!-- origin: legacy-lessons -->
# Tooling: Git Cicd

> Git workflow, editor setup, CLI CI, and the Lune runtime.
> Verify against current docs before relying on details.

## Contents

- [Git Workflows](#git-workflows)
  - [.gitignore — Complete Template](#gitignore-complete-template)
  - [Branching Strategy](#branching-strategy)
  - [Team Create + Git Coexistence](#team-create-git-coexistence)
- [VS Code Setup](#vs-code-setup)
  - [Recommended Extensions](#recommended-extensions)
  - [.vscode/settings.json](#vscodesettingsjson)
  - [.vscode/extensions.json](#vscodeextensionsjson)
  - [Debugging Tips](#debugging-tips)
- [CI/CD — GitHub Actions](#cicd-github-actions)
  - [Complete Workflow — `.github/workflows/ci.yml`](#complete-workflow-githubworkflowsciyml)
  - [CI Commands Summary](#ci-commands-summary)
- [Lune Runtime](#lune-runtime)
  - [Installation](#installation)
  - [Basic Usage](#basic-usage)
  - [Built-in Libraries](#built-in-libraries)
  - [Test Runner Example](#test-runner-example)
  - [Lune for Build Scripts](#lune-for-build-scripts)

---

## Git Workflows

### .gitignore — Complete Template

```gitignore
# Roblox place/model files (built from source via Rojo)
*.rbxlx
*.rbxl
*.rbxm
*.rbxmx

# If you use a base place file, un-ignore it:
# !base.rbxlx

# Wally packages (installed from registry, not committed)
/Packages/

# Wally lock file (optional: some teams commit this for reproducibility)
# wally.lock

# Rojo sourcemap (auto-generated)
sourcemap.json

# Selene generated std
roblox.yml

# OS files
.DS_Store
Thumbs.db

# Editor files
.vscode/
!.vscode/settings.json
!.vscode/extensions.json

# Aftman binaries
~/.aftman/

# Build output
/build/
/dist/
```

### Branching Strategy

```text
main (production — what's live in the game)
├── develop (integration branch)
│   ├── feature/combat-system
│   ├── feature/inventory-ui
│   ├── fix/respawn-bug
│   └── chore/update-packages
└── release/v1.2.0
```

- **Feature branches** for new gameplay systems.
- **Fix branches** for bug fixes.
- **Release branches** when preparing a deployment.
- Merge to `develop` via pull request with CI checks passing.
- Merge `develop` to `main` for releases.

### Team Create + Git Coexistence

For teams that use both Team Create (for level design) and Git (for code):

1. **Code** lives in the filesystem, synced via Rojo. Developers write code in VS Code and see changes in Studio via `rojo serve`.
2. **Level design / maps** are authored directly in Studio via Team Create.
3. To capture Studio changes in Git, periodically export the place file (`File > Save As > .rbxlx`) and commit it. Rojo builds on top of this base place.
4. Use a `base.rbxlx` that you DO commit (un-ignore in `.gitignore`) for non-code assets.

```bash
# Build flow with a base place file
rojo build default.project.json --output game.rbxlx --base base.rbxlx
```

---

## VS Code Setup

### Recommended Extensions

| Extension                  | ID                                 | Purpose                        |
| -------------------------- | ---------------------------------- | ------------------------------ |
| **Luau LSP**               | `JohnnyMorganz.luau-lsp`           | Autocomplete, type checking, go-to-definition |
| **Rojo**                   | `evaera.vscode-rojo`               | Rojo integration in VS Code    |
| **Selene**                 | `Kampfkarren.selene-vscode`        | Inline lint warnings           |
| **StyLua**                 | `JohnnyMorganz.stylua`             | Format-on-save                 |
| **Roblox LSP** (alt)       | `Nightrains.robloxlsp`            | Alternative LSP (older)        |

### .vscode/settings.json

```json
{
  "luau-lsp.sourcemap.enabled": true,
  "luau-lsp.sourcemap.rojoProjectFile": "default.project.json",
  "luau-lsp.sourcemap.autogenerate": true,
  "luau-lsp.types.roblox": true,
  "luau-lsp.diagnostics.enabled": true,
  "luau-lsp.completion.enabled": true,
  "luau-lsp.hover.enabled": true,

  "[luau]": {
    "editor.defaultFormatter": "JohnnyMorganz.stylua",
    "editor.formatOnSave": true,
    "editor.tabSize": 4,
    "editor.insertSpaces": false
  },

  "files.associations": {
    "*.luau": "luau",
    "*.lua": "luau"
  },

  "files.exclude": {
    "Packages/": true,
    "sourcemap.json": true
  }
}
```

### .vscode/extensions.json

```json
{
  "recommendations": [
    "JohnnyMorganz.luau-lsp",
    "evaera.vscode-rojo",
    "Kampfkarren.selene-vscode",
    "JohnnyMorganz.stylua"
  ]
}
```

### Debugging Tips

- **Luau LSP shows red squiggles on Roblox APIs:** Ensure `luau-lsp.types.roblox` is `true` and the sourcemap is being generated. Run `rojo sourcemap default.project.json -o sourcemap.json` manually if auto-generation fails.
- **Packages not resolving:** After `wally install`, regenerate the sourcemap. The LSP reads `sourcemap.json` to understand the full tree.
- **Type errors on third-party packages:** Some Wally packages lack type annotations. Use `-- luau-lsp ignore` or add type stubs.
- **Rojo plugin not connecting:** Ensure `rojo serve` is running and Studio has the Rojo plugin installed (install via the Rojo VS Code extension or Roblox plugin marketplace).

---

## CI/CD — GitHub Actions

### Complete Workflow — `.github/workflows/ci.yml`

```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  lint:
    name: Lint (Selene)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Aftman
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Generate Roblox standard library
        run: selene generate-roblox-std

      - name: Run Selene
        run: selene src/

  format:
    name: Format Check (StyLua)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Aftman
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Check formatting
        run: stylua --check src/

  analyze:
    name: Type Check (Luau LSP)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Aftman
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Install packages
        run: wally install

      - name: Generate sourcemap
        run: rojo sourcemap default.project.json -o sourcemap.json

      - name: Run Luau analysis
        run: luau-lsp analyze --sourcemap sourcemap.json --defs=globalTypes.d.luau src/

  test:
    name: Tests (Lune)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Aftman
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Run tests
        run: lune run tests/run

  build:
    name: Build Check
    runs-on: ubuntu-latest
    needs: [lint, format, test]
    steps:
      - uses: actions/checkout@v4

      - name: Install Aftman
        uses: ok-nick/setup-aftman@v0.4.2

      - name: Install packages
        run: wally install

      - name: Build place file
        run: rojo build default.project.json -o build.rbxl

      - name: Upload build artifact
        uses: actions/upload-artifact@v4
        with:
          name: game-build
          path: build.rbxl
          retention-days: 7
```

### CI Commands Summary

```bash
# Lint — exit code 1 on any warning/error
selene src/

# Format check — exit code 1 if any file is unformatted
stylua --check src/

# Build check — exit code 1 if project.json is invalid
rojo build default.project.json -o /dev/null

# Run tests via Lune
lune run tests/run
```

---

## Lune Runtime

Lune is a standalone Luau runtime for running scripts outside of Roblox. It is ideal for testing, build scripts, code generation, and tooling.

### Installation

```bash
aftman add lune-org/lune
# or
cargo install lune
```

### Basic Usage

```bash
# Run a Luau script
lune run script-name           # runs script-name.luau from current dir or .lune/

# Run from a specific path
lune run path/to/script.luau
```

### Built-in Libraries

Lune provides globals that replace Roblox services for external scripting:

```luau
-- .lune/example.luau
local fs = require("@lune/fs")
local net = require("@lune/net")
local process = require("@lune/process")
local stdio = require("@lune/stdio")
local task = require("@lune/task")

-- Read a file
local content = fs.readFile("src/shared/Config.luau")
print("File length:", #content)

-- HTTP request
local response = net.request("https://api.example.com/data")
print("Status:", response.statusCode)

-- Run a shell command
local result = process.spawn("rojo", { "sourcemap", "default.project.json", "-o", "sourcemap.json" })
print("Exit code:", result.code)

-- Prompt user
local answer = stdio.prompt("confirm", "Run tests?")
if answer then
    print("Running tests...")
end
```

### Test Runner Example

```luau
-- tests/run.luau (executed via `lune run tests/run`)
local fs = require("@lune/fs")
local process = require("@lune/process")

local passed = 0
local failed = 0

local function runTest(name: string, testFn: () -> ())
    local success, err = pcall(testFn)
    if success then
        passed += 1
        print(`  PASS: {name}`)
    else
        failed += 1
        print(`  FAIL: {name} — {err}`)
    end
end

local function assertEqual(actual: any, expected: any, message: string?)
    if actual ~= expected then
        error(message or `Expected {expected}, got {actual}`)
    end
end

-- Example tests
runTest("math works", function()
    assertEqual(2 + 2, 4)
end)

runTest("string concat", function()
    assertEqual("hello" .. " " .. "world", "hello world")
end)

print(`\nResults: {passed} passed, {failed} failed`)

if failed > 0 then
    process.exit(1)
end
```

### Lune for Build Scripts

```luau
-- .lune/build.luau
local process = require("@lune/process")
local fs = require("@lune/fs")

-- Install packages
print("Installing packages...")
local wally = process.spawn("wally", { "install" })
assert(wally.code == 0, "wally install failed")

-- Generate sourcemap
print("Generating sourcemap...")
local sourcemap = process.spawn("rojo", { "sourcemap", "default.project.json", "-o", "sourcemap.json" })
assert(sourcemap.code == 0, "sourcemap generation failed")

-- Build
print("Building place file...")
if not fs.isDir("build") then
    fs.writeDir("build")
end

local build = process.spawn("rojo", { "build", "default.project.json", "-o", "build/game.rbxl" })
assert(build.code == 0, "rojo build failed")

print("Build complete: build/game.rbxl")
```

---
