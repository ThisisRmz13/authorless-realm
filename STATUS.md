# Authorless Realm — build status

Dec 17, 2026. Contract upgraded with LLM validator canon endorsement (`sha256: be5a667ce76cb1d47c6f5c465f8f295a5f1d56243f5a48d8be27bd2b7f17b535`), tested on a separate pre-demo deploy, deployed and seeded to 25/40 rulings on Studionet (`0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1`), static frontend (`site/`) rebuilt with RPC rate-limit backoff/caching, GitHub link, updated Canon Memory copy, favicon, meta description, and mobile layout fixes, and verified live read-only against Studionet. Ready to push to GitHub (`origin main`), confirm Cloudflare deployment, and resubmit.

## Deployments (Studionet)

- **LLM canon-endorsement deploy (active public demo):** `0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1`
  - Deploy tx: `0x01b7a18f27762939de6a9d78868756fc6782450fd564c8d2a61dcafa12fb0e1d` (`ACCEPTED`)
  - Contract file sha256: `be5a667ce76cb1d47c6f5c465f8f295a5f1d56243f5a48d8be27bd2b7f17b535`
  - World state: **25 / 40** campaign-1 rulings (`season_closed=false`, 15 turns open for reviewers), `campaign:2` untouched (`turn_counter=0`), **canon_count=8** (4 setup + 4 live: `fact:000005` from `ruling:000001`, `fact:000006` from `ruling:000004`, `fact:000007` from `ruling:000014`, `fact:000008` from `ruling:000018`), 1 cheat-log entry (`ruling:000003` with upheld appeal), 0 injection entries.
  - Seeded test characters (all active, unlocked, at `loc:emberford-gate`):
    - Kael (`rogue`): 100 HP, 50 XP, 17 pts, 9 turns, no items
    - Mira (`ranger`): 90 HP, 60 XP, 18 pts, 8 turns — carries `Silver Dagger` (`item:000002`, earned `campaign:1` `ruling:000005`) and `Iron Mace` (`item:000004`, earned `campaign:1` `ruling:000014`)
    - Orrin (`warrior`): 100 HP, 60 XP, 20 pts, 8 turns — carries `Iron Mace` (`item:000001`, earned `campaign:1` `ruling:000002`) and `Silver Dagger` (`item:000003`, earned `campaign:1` `ruling:000009`)
  - Evidence: `deploy-public-*`, `seed-public-*`, `seed-public-final-state.json` (14/14 checks `PASS`), with `seed-public-results.json` containing the same final state.

- **Pre-demo LLM canon test deploy (archived test contract):** `0xf4210204fE73A988d92f54f43ECab7F1773458d8`
  - Deploy tx: `0x3218efb85e61aa68808b8560e359e5bdcd59da5a8a9a4018e859ca6a1ba2da19` (`ACCEPTED`)
  - Contract file sha256: `be5a667ce76cb1d47c6f5c465f8f295a5f1d56243f5a48d8be27bd2b7f17b535`
  - 3 canon-producing actions endorsed and appended (`canon_count` 4 -> 7); 3 canon-contradicting actions rejected in main judgment (`valid_action=false`) before reaching canon endorsement.

- **Previous Jaccard canon-endorsement deploy (archived/superseded, `*.old2`):** `0x8674165e6a31485A741D895D2bf411D46136b8a7`
  - Deploy tx: `0xf2cdc0cf28545747bf35dc4cf157d2a4d4ca3d827b0850f4be9b2dd035d7cf21` (`ACCEPTED`)
  - Contract file sha256: `b5ea47f288de4f1428097f0a483b8c3d99ea68f19ee2fb6f65d78ccfdb156f56`

- **Initial public demo deploy (archived/superseded, `*.old.json`):** `0x1863B30Dc92fd49C1c3A4E5940A1283530f66f57`
  - Deploy tx: `0xf5a5a1e01b2981853e6004d1efc2cc6635488b726af18b4badba5e44d3b77bd3` (`ACCEPTED`)
  - Contract file sha256: `7f881ea80b4c33ac2b3083cac7e763291199b8eed5374f1754df7067cd510fa1`

- **v2 test deploy (archived test evidence):** `0x0266c48F3326cA82B98e6097325eA92Ef46a70b1`
  - Deploy tx: `0x59309e588037601fbd6b03916ca3975758502e7c66a04f46f93f9ef978786c4d`
  - Contract file sha256: `7f881ea80b4c33ac2b3083cac7e763291199b8eed5374f1754df7067cd510fa1`

- **v1 evidence deploy (archived, closed):** `0xeDA0bac146eCD6191DaA0d76bb558fca5b8D5e66`
  - Deploy tx: `0x67507139e4d98144cf83c50709bb51cd5c7342ce37d4ad045b6236aa16dee2a9`
  - Contract file sha256: `1c6ce0e60f9082a1b43db72707fb6d1c65becfa099105dbcc3812aff2a7a62f1`

## LLM canon endorsement fix

- **Contract:** `0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1`
- **Deploy tx:** `0x01b7a18f27762939de6a9d78868756fc6782450fd564c8d2a61dcafa12fb0e1d`
- **Contract sha256:** `be5a667ce76cb1d47c6f5c465f8f295a5f1d56243f5a48d8be27bd2b7f17b535`
- **Live verification (Studionet):** `ruling_count=25`, `canon_count=8` (4 setup + 4 live: `fact:000005` from `ruling:000001`, `fact:000006` from `ruling:000004`, `fact:000007` from `ruling:000014`, `fact:000008` from `ruling:000018`), `season_closed=false`, campaign 2 turn 0, 14/14 final checks `PASS`.
- **Fix:** `submit_action` step 3b replaces token-overlap matching with an LLM validator judgment of the leader's exact `canon_fact`. When `canon_eligible(proposal)` is true, the leader returns its exact `canon_fact`, and each validator runs `build_canon_prompt` against the untrusted action, ruling reason, and the existing canon window (`select_canon_facts`: last 10 facts + location-relevant facts up to 20 total, read before any nondet block). Only JSON `{"endorse": true}` endorses; `false`, malformed output, or any error counts as not endorsed.
- **Measured UNDETERMINED rate:** `7` failed action submissions / `32` total action submissions = **21.88%** (`7 / 33 = 21.21%` including the accepted appeal):
  - Action 1 attempt 1 (`0x1d5cf0d528e9787fd2b458b8f4e66b3462103bbbbea6f449d78b9bf625d88ab8`): main ruling consensus (`has_canon_fact=false`, block 0).
  - Action 2 attempts 1 & 2 (`0xf64df3aed3fb10469fda688b1f547d317be8772cfda473d803ea027674e0181c`, `0x186fca442dde2023f5726108e7013fa5f4525e799b5d525a6400ed6a04356e6a`): main ruling consensus (`nondet_disagree=0` on attempt 1; malformed/empty leader JSON on attempt 2).
  - Original Action 7 attempts 1, 2, 3 (`0x5ec77f322ab0f7218608e1cf9272b37cce216fe3bd162a46068de53938975872`, `0x2d481b4f72ab9cdfe7e66cf492f375b2a70ca7302db9c49b089f3017a167b9c8`, `0x3b5cf731c63f1548ed9132a1ae417aafa08d9b2ae890cc342a9ff64e7fbc0a97`): main ruling consensus (`nondet_disagree=0` on ambiguous `0/0` vs `10/3` wording; rewritten Action 7 passed on attempt 1).
  - Action 9 attempt 1 (`0xa59a0bc38abd5e91b0e0a3421cac32837c3ef3fea53afd5de132b6b8f8aa2177`): main ruling consensus (`nondet_disagree=0`).
- **Measured canon-endorsement behavior:** 0 of 7 `UNDETERMINED` failures occurred in canon endorsement; all 4 canon-proposing rulings (`fact:000005`..`fact:000008`) were endorsed and appended. `file_appeal` appends only deterministic contract text (`"Appeal overturned ruling " + ruling_id + "."`) after validator consensus on overturn; no unendorsed LLM append path exists.
- **Frontend:** `site/src/config.js` points at `0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1`; `site/dist` rebuilt with RPC rate-limit backoff/caching, reduced initial RPC calls, incremental `Load Older Rulings`, `Reset filters`, GitHub repo links, updated Canon Memory description, favicon, meta description, and 390px mobile overflow fixes. Verified live via `vite preview` against Studionet (0 console errors, 0 failed network requests, 0 HTTP 429).

## Proven & verified

- `selfcheck.py`: **120/120 pass**.
- No wall-clock timestamps anywhere in contract records.
- Consensus failures surface as `UNDETERMINED` transactions (no state change, no penalty, turn not consumed).
- Static frontend (`site/` + `site/dist/`): Vite + `genlayer-js`, rebuilt and verified live read-only against `0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1` (`25/40`, 8 canon facts, 1 cheat log, hash match, mobile 390px 0 overflow).

## Remaining work

- Push `main` to GitHub (`git push origin main`).
- Confirm Cloudflare Pages deploys the updated `site/dist`.
- Submit the corrected contribution form.

No main wallet used anywhere; test accounts only.
