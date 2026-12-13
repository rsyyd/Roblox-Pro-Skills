# Standard: Security

<!-- origin: authored -->
<!-- confidence: baseline rules; the threat catalogue lives in references/security/* -->

## Rules

1. **The server decides.** Clients send intent; the server validates, recomputes, and applies.
   Anything else is a vulnerability, not a shortcut.
2. **Every remote uses the pipeline.** Schema → finite/range → rate limit → state → ownership →
   server recompute → mutate (`references/rigs/remote-auth.md`). No exceptions, including "internal"
   remotes — clients can fire anything that replicates.
3. **No authoritative data on the client.** Currency, inventory, drop tables, admin flags, pricing
   rules, and secrets stay in `ServerScriptService`/`ServerStorage`.
4. **Rate limit anything client-triggerable**: remotes, ProximityPrompts, ClickDetectors, Touched
   handlers with gameplay effects, purchase prompts.
5. **Purchases are idempotent.** One `ProcessReceipt` handler, keyed by `PurchaseId`, grant-then-save,
   return `PurchaseGranted` only after persistence succeeds.
6. **Trades and transfers are atomic** with a two-phase confirm and a server-side ownership check;
   never trust item ids or counts from either side.
7. **Movement/hit validation is server-side** where it matters: range, line of sight, cooldown, state.
   Accept that some movement desync is normal; do not build client anti-cheat as security.
8. **Obfuscation is not security.** Assume every replicated script is readable.
9. **Test the hostile path**: wrong types, NaN, huge numbers, spoofed instances, floods, replay.
10. **Log security-relevant denials** at a low rate (sampled) so abuse is visible without log spam.

## Review triggers

New remote, new client-controlled value reaching state, new purchase path, new cross-server message,
new player-to-player transfer, any `LoadCharacter`/teleport flow.

Related: `references/security/current-api.md`, `references/security/checklist.md`,
`references/security/exploit-vectors.md`, `references/rigs/remote-auth.md`.
