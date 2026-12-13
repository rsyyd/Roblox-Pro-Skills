<!-- origin: authored -->
# Publishing and the store page

Publish early, publish often, and do the store page from facts in Config. The owner presses Publish; no
tool can do it for them.

## Publish a private place early

As soon as the vertical slice runs, the owner publishes privately:

Studio > File > Publish to Roblox As > new experience > **private**.

Without a published place there are no DataStores, no Open Cloud, no products, and no real
leaderboards. Say this on day one so nobody waits for saves that cannot exist.

## Every update

1. The owner opens the place, then **File > Publish to Roblox** and picks the **existing** game.
   Publishing as a new game starts with empty saves and empty boards, because data belongs to one game.
2. If the place was opened from a local `.rbxlx`, Studio asks where to publish. Choose the existing
   experience.
3. Live servers keep old code. Creator Hub > the game > Server management > restart servers, or wait
   for them to empty.
4. Say plainly that no tool can publish for the owner. Do not make them wait for one that cannot.

## Settings checklist

| Where | Setting |
|---|---|
| Studio > Game Settings > Security | Enable Studio Access to API Services: on. HTTP requests only if needed |
| Creator Hub > Places > (place) > Access | Maximum Visitor Count (the server size from the brief; it cannot be set from code) |
| Creator Hub > Configure > Basic info | Title, description, genre, devices (computer, phone, tablet, console) |
| Creator Hub > Places > Icon / Thumbnails | Icon 512×512; up to 10 thumbnails at 1920×1080 |
| Creator Hub > Maturity & Compliance | Questionnaire: required to go public, and to unlock console |
| Creator Hub > Monetization | Passes and products, or create them through Open Cloud |
| Creator Hub > Configurations > Leaderboard | Optional; see `references/networking/social-and-events.md` for the two kinds |
| Creator Hub > Localization | Auto-translate on |

## How the agent helps with Creator Hub

Use the access chosen in R10:

- **the owner's signed-in browser**: the owner clicks, the agent reads and guides;
- **a built-in browser** after the owner signs in there; never type a password;
- **Open Cloud scopes** granted through the Studio Assistant or the local bridge.

If none exists, give exact click paths instead. Do not claim access you have not been granted.

## Maturity questionnaire

Answer carefully, with a one-line reason per answer so it can be redone fast. One attempt came out 13+
and blocked under-13 players. The facts that move the rating:

- chat and voice;
- private servers;
- **paid random items** (keep them none: fixed-amount packs only);
- violence, blood, scary content.

## Store page

- **Title**: short, searchable, with the hook in it. Lock it early; it drives the logo, icon, and copy.
- **Description**: what you do, the best features, update notes. Generate the facts from Config (zone
  counts, roster size) so they cannot drift. One real store page claimed 12 countries when there were
  13.
- **Icon**: the hero in action, bold, readable at 64 px. Make three options and let the owner pick.
- **Thumbnails**: show the **real** game, the right vehicle or character, one to three words each
  ("LAUNCH TO SPACE!", "HOW FAR CAN YOU GO?"). The genre dossiers in `references/reference-games/` warn
  where a thumbnail promises more than the gameplay delivers.
- **Store video**: three uploads a month and rejections count. No ads, no "PLAY NOW", no calls to
  action, no subjective claims, no non-catalog music. Cut a muted, store-safe version separate from
  the social trailer.

## Go-live checklist

Report every line, with the publish gate status vocabulary:

- [ ] Played on a real phone and with a controller, or listed as not tested.
- [ ] Save, leave, rejoin keeps progress (published place, API access on).
- [ ] Every product: button → prompt → grant → UI updates → survives rejoin.
- [ ] No "coming soon" buttons, debug multipliers, or test DataStore names in Config.
- [ ] Max players set; API access on.
- [ ] Icon, thumbnails, title, description, genre, devices, maturity done.
- [ ] Placeholder list reviewed; anything still a placeholder is accepted by the owner.
- [ ] Published to the **existing** game; old servers restarted.

Related: `references/rigs/publish-gate.md`, `workflows/ship-game.md`,
`references/monetization/gamepasses-products.md`, `references/design/review-loop.md`.
