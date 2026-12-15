# Authorless Realm — build status

Dec 14, 2026. Contract frozen, live on Studionet (seeded to 25/40 rulings), static frontend built and verified live, repo cleaned, and `README.md` updated. Only external deployment, GitHub push, and demo video remain.

## Deployments (Studionet)

- **Public demo deploy (active):** `0x1863B30Dc92fd49C1c3A4E5940A1283530f66f57`
  - Deploy tx: `0xf5a5a1e01b2981853e6004d1efc2cc6635488b726af18b4badba5e44d3b77bd3` (`ACCEPTED`)
  - Contract file sha256: `7f881ea80b4c33ac2b3083cac7e763291199b8eed5374f1754df7067cd510fa1`
  - World state: **25 / 40** campaign-1 rulings (`season_closed: false`, 15 turns open for reviewers), `campaign:2` untouched (`turn_counter: 0`), 7 canon facts (4 setup + 3 live), 2 cheat-log entries (`ruling:000003` with upheld appeal; `ruling:000024`), 0 injection entries.
  - Seeded test characters (all active, unlocked, at `loc:emberford-gate`):
    - Kael (`rogue`): 100 HP, 50 XP, 17 pts, 9 turns
    - Mira (`ranger`): 90 HP, 60 XP, 18 pts, 8 turns — carries `Silver Dagger` (`item:000002`, earned `campaign:1` `ruling:000005`) and `Iron Mace` (`item:000003`)
    - Orrin (`warrior`): 90 HP, 20 XP, 6 pts, 8 turns — carries `Iron Mace` (`item:000001`)
  - Evidence: `deploy-public-*`, `seed-public-*`, `seed-public-final-state.json` (14/14 checks `PASS`).

- **v2 test deploy (kept as test evidence):** `0x0266c48F3326cA82B98e6097325eA92Ef46a70b1`
  - Deploy tx: `0x59309e588037601fbd6b03916ca3975758502e7c66a04f46f93f9ef978786c4d`
  - Contract file sha256: `7f881ea80b4c33ac2b3083cac7e763291199b8eed5374f1754df7067cd510fa1`
  - Evidence (`day2-v2-*`): 20-action test `2/20` consensus failures (`UNDETERMINED`), reward anchors working (`10/3`, `20/8`), `close_season` tested from non-deployer (`Only the deployer can close the season`) and deployer (`Season cannot close yet: campaign 1 has 18 of 40 rulings`).

- **v1 evidence deploy (archived, closed):** `0xeDA0bac146eCD6191DaA0d76bb558fca5b8D5e66`
  - Deploy tx: `0x67507139e4d98144cf83c50709bb51cd5c7342ce37d4ad045b6236aa16dee2a9`
  - Contract file sha256: `1c6ce0e60f9082a1b43db72707fb6d1c65becfa099105dbcc3812aff2a7a62f1`
  - Evidence (`day2-*`, `finish*`, `close-season.txt`, `claim-hof.txt`): 40 campaign-1 rulings, Silver Dagger cross-campaign use (`ruling:000036` -> `ruling:000038/000039`), appeal upheld (`ruling:000033`), season closed, Hall of Fame claimed.

## Proven & verified

- `selfcheck.py`: **110/110 pass** after cleanup (v2 contract fixes: deployer-only `close_season`, no loot from remote campaign, `cheats_flagged` decremented on overturn, prompt reward anchors `0/0`, `10/3`, `20/8`).
- No wall-clock timestamps anywhere in contract records.
- Consensus failures surface as `UNDETERMINED` transactions (no state change, no penalty, turn not consumed).
- Static frontend (`site/` + `site/dist/`): Vite + `genlayer-js`, verified live against Studionet (`0` console errors on load, `Hash match: MATCH` on `ruling:000005` & `ruling:000025`, live `preview_clamp`, mobile `375x812` clean).
- Repo cleanup complete (`previews/`, `_*`, `DEEPSEEK-BRIEF.md`, `__pycache__` removed; `.gitignore` updated; `README.md` updated).

## Remaining work (Stage 5)

- Deploy `site/dist/` to Cloudflare Pages or Netlify (get Play link).
- Push public repo to GitHub (get Repo link) and replace the two `TODO` links in `README.md`.
- Record 90-second demo video, final explorer name check, and submit.

No main wallet used anywhere; test accounts only.
