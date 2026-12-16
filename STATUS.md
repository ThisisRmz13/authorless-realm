# Authorless Realm — build status

Dec 16, 2026. Contract frozen with the validator canon-endorsement fix, new public demo deployed and seeded to 25/40 rulings, static frontend rebuilt against it, and `README.md`/`design.md` canon handling updated. Only external deployment confirmation, GitHub push, and demo video remain.

## Deployments (Studionet)

- **Canon endorsement fix deploy (active public demo):** `0x8674165e6a31485A741D895D2bf411D46136b8a7`
  - Deploy tx: `0xf2cdc0cf28545747bf35dc4cf157d2a4d4ca3d827b0850f4be9b2dd035d7cf21` (`ACCEPTED`)
  - Contract file sha256: `b5ea47f288de4f1428097f0a483b8c3d99ea68f19ee2fb6f65d78ccfdb156f56`
  - World state: **25 / 40** campaign-1 rulings (`season_closed=false`, 15 turns open for reviewers), `campaign:2` untouched (`turn_counter=0`), **canon_count=6** (4 setup + 2 live: `fact:000005` from `ruling:000004`, `fact:000006` from `ruling:000008`), 1 cheat-log entry (`ruling:000003` with upheld appeal), 0 injection entries.
  - Seeded test characters (all active, unlocked, at `loc:emberford-gate`):
    - Kael (`rogue`): 100 HP, 40 XP, 14 pts, 9 turns, no items
    - Mira (`ranger`): 90 HP, 60 XP, 18 pts, 8 turns — carries `Silver Dagger` (`item:000002`, earned `campaign:1` `ruling:000005`) and `Iron Mace` (`item:000004`, earned `ruling:000014`)
    - Orrin (`warrior`): 100 HP, 50 XP, 17 pts, 8 turns — carries `Iron Mace` (`item:000001`, earned `ruling:000002`) and `Silver Dagger` (`item:000003`, earned `ruling:000009`)
  - Evidence: `deploy-public-*`, `seed-public-*`, `seed-public-final-state.json` (14/14 checks `PASS`), with `seed-public-results.json` containing the same final state.

- **Old public demo deploy (archived/superseded by canon endorsement fix):** `0x1863B30Dc92fd49C1c3A4E5940A1283530f66f57`
  - Deploy tx: `0xf5a5a1e01b2981853e6004d1efc2cc6635488b726af18b4badba5e44d3b77bd3` (`ACCEPTED`)
  - Contract file sha256: `7f881ea80b4c33ac2b3083cac7e763291199b8eed5374f1754df7067cd510fa1`
  - Pre-fix evidence kept in `*.old.json`, `deploy-public-old-raw.txt`, `seed-public-old-raw.txt`, and `seed-public-run.old.log`.

- **v2 test deploy (archived test evidence):** `0x0266c48F3326cA82B98e6097325eA92Ef46a70b1`
  - Deploy tx: `0x59309e588037601fbd6b03916ca3975758502e7c66a04f46f93f9ef978786c4d`
  - Contract file sha256: `7f881ea80b4c33ac2b3083cac7e763291199b8eed5374f1754df7067cd510fa1`
  - Evidence (`day2-v2-*`): 20-action test `2/20` consensus failures (`UNDETERMINED`), reward anchors working (`10/3`, `20/8`), `close_season` tested from non-deployer (`Only the deployer can close the season`) and deployer (`Season cannot close yet: campaign 1 has 18 of 40 rulings`).

- **v1 evidence deploy (archived, closed):** `0xeDA0bac146eCD6191DaA0d76bb558fca5b8D5e66`
  - Deploy tx: `0x67507139e4d98144cf83c50709bb51cd5c7342ce37d4ad045b6236aa16dee2a9`
  - Contract file sha256: `1c6ce0e60f9082a1b43db72707fb6d1c65becfa099105dbcc3812aff2a7a62f1`
  - Evidence (`day2-*`, `finish*`, `close-season.txt`, `claim-hof.txt`): 40 campaign-1 rulings, Silver Dagger cross-campaign use (`ruling:000036` -> `ruling:000038/000039`), appeal upheld (`ruling:000033`), season closed, Hall of Fame claimed.

## Canon endorsement fix

- **Contract:** `0x8674165e6a31485A741D895D2bf411D46136b8a7`
- **Deploy tx:** `0xf2cdc0cf28545747bf35dc4cf157d2a4d4ca3d827b0850f4be9b2dd035d7cf21`
- **Contract sha256:** `b5ea47f288de4f1428097f0a483b8c3d99ea68f19ee2fb6f65d78ccfdb156f56`
- **Live verification (Studionet):** `ruling_count=25`, `canon_count=6` (4 setup + 2 live: `fact:000005` from `ruling:000004`, `fact:000006` from `ruling:000008`), `season_closed=false`, campaign 2 turn 0, 14/14 final checks `PASS`.
- **Fix:** `submit_action` adds a separate canon-endorsement round: when the leader's proposal is canon-eligible, validators independently produce a canon fact from a narrow prompt and must endorse the leader's wording (token-overlap Jaccard >= 0.4) before the canon fact is appended.
- **Measured UNDETERMINED rate:** 4 failed submissions / 29 total submissions = **13.8%** (4 of 25 actions retried: actions 7, 9, 11, 13). Full failed tx hashes:
  - Action 7 (Kael): `0x32e28cfa48ec78d1e61a9336ff68adbb8f1e14378c6cdc2a778ffb69f28e841a` (leader `has_canon_fact=false`; main ruling consensus)
  - Action 9 (Orrin): `0xec84cc03994c3c1adb1fd989a96ccae2d7e4392975dbbe55446f19e2978610f6` (leader `has_canon_fact=false`; main ruling consensus)
  - **Action 11 (Mira) — "unendorsed canon rejected" evidence:** `0x9d97f485f594b8a05d46cc157e9118ef3dd0f87c3ede3a55e14d2fe2b74d919d` — the leader proposal had `has_canon_fact=true` (`"Mira observes the wight's patrol pattern from the barrow stones at dusk."`); the transaction ended `UNDETERMINED`, no state or canon changes (`get_canon` 6 before -> 6 after; `fact:000007` was never appended). Mira's successful retry became `ruling:000011` with no canon fact appended.
  - Action 13 (Kael): `0x0c8e6d5441c75ad4a8e148764ea4ccd7fdd755daaae6288c698b219813e46647` (leader `has_canon_fact=false`; main ruling consensus)
- **Measured canon-endorsement behavior:** when the leader's canon fact is not endorsed, the whole transaction ends `UNDETERMINED`; no state or canon changes, and the player can resubmit. The sample is small: 3 canon-proposing leaders (rulings 4 and 8 were endorsed and appended; action 11 attempt 1 was not endorsed and the transaction was not finalized). Per-validator traces were unavailable, so the exact validator split is not isolated.
- **Frontend:** `site/src/config.js` points at the new contract; `site/dist` rebuilt and verified against `get_world()` (`ruling_count=25`).

## Proven & verified

- `selfcheck.py`: **115/115 pass**.
- No wall-clock timestamps anywhere in contract records.
- Consensus failures surface as `UNDETERMINED` transactions (no state change, no penalty, turn not consumed).
- Static frontend (`site/` + `site/dist/`): Vite + `genlayer-js`, rebuilt against the new contract and reading live Studionet state (`get_world()` returns `ruling_count=25`).
- Repo cleanup complete (`previews/`, `_*`, `DEEPSEEK-BRIEF.md`, `__pycache__` removed; `.gitignore` updated; `README.md` updated).

## Remaining work (Stage 5)

- Push public repo to GitHub (no push performed here).
- Confirm hosted frontend serves the rebuilt `site/dist` (Play link already in `README.md`).
- Record 90-second demo video, final explorer name check, and submit.

No main wallet used anywhere; test accounts only.
