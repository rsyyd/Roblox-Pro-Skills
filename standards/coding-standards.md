# Standard: Coding

<!-- origin: authored -->
<!-- confidence: baseline rules; the "why" lives in the linked references -->

## Rules

1. **Language**: Luau, `--!strict` on modules by default. A script that cannot be strict needs a
   comment naming the specific reason (next line, not a wall of text).
2. **Style**: StyLua defaults (`.stylua.toml` in repo); Selene clean. Formatting is never argued.
3. **Naming**: PascalCase types/modules/services; camelCase values and functions; SCREAMING_SNAKE
   constants. Names say what they hold, not how they are implemented (`currencyBalance`, not
   `data2`).
4. **No globals**: shared code is a ModuleScript with an explicit `require` path. `getfenv`/`setfenv`
   and the `shared` table are banned.
5. **Client/server split**: server code never trusts client data; client code never computes
   gameplay truth. Every script states its RunContext in the header comment.
6. **One responsibility per module**; when a module grows a second reason to change, split it.
7. **Cleanup**: every connection, instance, thread, or tween created has an owner that destroys it.
   `Instance:Destroy()` over `Parent = nil`; `task.cancel` over orphaned loops; use
   `Trove`/`Maid`-style cleanup only if the project already includes one.
8. **Errors**: expected failures use `pcall` with a named reason in the failure path; unexpected
   failures surface loudly. Silent `pcall` without handling is banned.
9. **No deprecated APIs** (list: `references/luau/deprecated-apis.md`). Yielding API calls use the
   `*Async` variants.
10. **Magic numbers** become named constants in a config module. Anything tunable by design lives in
    one config place, not inline.
11. **Comments** explain why, never what. Code that needs a "what" comment is rewritten instead.
12. **Types across boundaries**: every public module exports its types; data crossing the client
    boundary has a shared type definition in `ReplicatedStorage`.

## Script header

Every script file starts with a location + context comment:

```luau
--!strict
-- ServerScriptService/Modules/CombatService.lua (RunContext: Server)
```

## Review checklist (fast pass)

- [ ] Strict mode on, or reason given
- [ ] No deprecated API (see `references/luau/deprecated-apis.md`)
- [ ] Connections and instances have cleanup paths
- [ ] Client input paths validated server-side (`references/rigs/remote-auth.md`)
- [ ] No unused requires, no dead code, no commented-out blocks
- [ ] Magic numbers promoted to config

Related: `references/luau/best-practices.md`, `references/luau/current-api.md`,
`references/luau/core.md`.
