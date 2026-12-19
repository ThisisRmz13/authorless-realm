# Authorless Realm — build status

Dec 19, 2026. Contract upgraded to require the canon-round payload to equal the first-round `leader_canon` candidate before asking validators to endorse it, and to verify and assign the returned `endorsed_canon` string (`sha256: aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a`), verified offline (`selfcheck.py` **122/122** pass), deployed and seeded to 25/40 rulings on Studionet (`0x87A218d702118B4642EC009779db4aE92A642966`). Static frontend (`site/`) updated to point at `0x87A218d702118B4642EC009779db4aE92A642966`.

## Deployments (Studionet)

- **Active public demo (canon-round equality fix):** `0x87A218d702118B4642EC009779db4aE92A642966`
  - Deploy tx: `0xabb52b0218ca28cce813a05fe5dfc71477c56eeccbf6fdf9fe88411f654ccef9` (`ACCEPTED`)
  - Contract file sha256: `aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a`
  - World state: **25 / 40** campaign-1 rulings (`season_closed=false`, 15 turns open for reviewers), `campaign:2` untouched (`turn_counter=0`), **canon_count=9** (4 setup + 5 live endorsed: `fact:000005` from `ruling:000004`, `fact:000006` from `ruling:000007`, `fact:000007` from `ruling:000008`, `fact:000008` from `ruling:000009`, `fact:000009` from `ruling:000014`), 1 cheat-log entry (`ruling:000003` with upheld appeal), 0 injection entries.
  - Seeded test characters (all active, unlocked, at `loc:emberford-gate`):
    - Kael (`rogue`): 100 HP, 60 XP, 18 pts, 9 turns, no items
    - Mira (`ranger`): 90 HP, 60 XP, 18 pts, 8 turns, carries `Silver Dagger` (`item:000002`, earned `campaign:1` `ruling:000005`) and `Iron Mace` (`item:000004`, earned `campaign:1` `ruling:000014`)
    - Orrin (`warrior`): 100 HP, 50 XP, 17 pts, 8 turns, carries `Iron Mace` (`item:000001`, earned `campaign:1` `ruling:000002`) and `Silver Dagger` (`item:000003`, earned `campaign:1` `ruling:000009`)
  - Evidence: `deploy-public-*`, `seed-public-*`, `seed-public-final-state.json` (14/14 checks `PASS`), `seed-public-results.json`.

- **Previous LLM canon-endorsement deploy (archived/superseded, `*.old3`):** `0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1`
  - Deploy tx: `0x01b7a18f27762939de6a9d78868756fc6782450fd564c8d2a61dcafa12fb0e1d` (`ACCEPTED`)
  - Contract file sha256: `be5a667ce76cb1d47c6f5c465f8f295a5f1d56243f5a48d8be27bd2b7f17b535`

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

## Canon-round equality fix

- **Contract:** `0x87A218d702118B4642EC009779db4aE92A642966`
- **Deploy tx:** `0xabb52b0218ca28cce813a05fe5dfc71477c56eeccbf6fdf9fe88411f654ccef9`
- **Contract sha256:** `aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a`
- **Live verification (Studionet):** `ruling_count=25`, `canon_count=9` (4 setup + 5 live endorsed: `fact:000005` from `ruling:000004`, `fact:000006` from `ruling:000007`, `fact:000007` from `ruling:000008`, `fact:000008` from `ruling:000009`, `fact:000009` from `ruling:000014`), `season_closed=false`, campaign 2 turn 0, 14/14 final checks `PASS`.
- **Fix:** `submit_action` step 3b requires `fact == leader_canon` inside `canon_validator_fn` BEFORE calling `gl.nondet.exec_prompt`, and captures/verifies `endorsed_canon == leader_canon` from `gl.vm.run_nondet_unsafe` before assigning `proposal["canon_fact"]` (clearing canon if mismatched or raised).
- **Measured UNDETERMINED rate:** `1` failed action submission / `26` total action submissions = **3.85%** (`1 / 27 = 3.70%` including the accepted appeal): attempt 1 of action 4 (`0xe426f17396f8b0464517572d68091192031b6ebb2f28f2af6355475ba0e683d9`).
- **Frontend:** `site/src/config.js` points at `0x87A218d702118B4642EC009779db4aE92A642966` (`sha256: aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a`).

## Proven & verified

- `selfcheck.py`: **122/122 pass** (including `mismatched canon payload rejected before validator LLM` and `mismatched canon return value never appends round-1 fact`).
- No wall-clock timestamps anywhere in contract records.
- Consensus failures surface as `UNDETERMINED` transactions (no state change, no penalty, turn not consumed).
- Static frontend (`site/` + `site/dist/`): Vite + `genlayer-js`, rebuilt and verified live against `0x87A218d702118B4642EC009779db4aE92A642966` (`25/40`, 9 canon facts, 1 cheat log, hash match, mobile 375x812 0 overflow).

## Remaining work

- Push `main` to GitHub (`git push origin main`).
- Confirm Cloudflare Pages deploys the updated `site/dist`.
- Submit the corrected contribution form.

No main wallet used anywhere; test accounts only.
