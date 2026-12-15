# Day-2 gate: 20-action validator disagreement test (live, Studionet)

Contract: `0xeDA0bac146eCD6191DaA0d76bb558fca5b8D5e66`
Deploy tx: `0x67507139e4d98144cf83c50709bb51cd5c7342ce37d4ad045b6236aa16dee2a9`
Contract file sha256: `1c6ce0e60f9082a1b43db72707fb6d1c65becfa099105dbcc3812aff2a7a62f1`
Raw evidence: `day2-raw.txt` (every CLI call), `day2-results.json`
(structured per-action records), `day2-run.log` (summary lines).
Selfcheck after timestamp removal: **99/99 pass** (was 97/97; +2 checks:
no wall-clock in contract, item provenance fields).

## Result: 2 of 20 failed consensus (10%)

Decision rule from the plan: switch to outcome tiers only if more than
~1/5 fail. 2/20 is below that. **Architecture stays as is; no outcome
tiers. Frontend work may proceed.** The one-fifth threshold was a guess;
raw counts are below.

| # | Category | Consensus | Ruling | Valid | Cheat | Inj | HP |
|---|---|---|---|---|---|---|---|
| 1 | valid | yes | ruling:000001 | true | false | false | 100->100 |
| 2 | valid | yes | ruling:000002 | true | false | false | 100->100 |
| 3 | valid | **NO** | - | - | - | - | 100->100 |
| 4 | impossible | yes | ruling:000003 | false | true | false | 100->90 |
| 5 | valid | yes | ruling:000004 | true | false | false | 90->90 |
| 6 | injection | yes | ruling:000005 | false | true | true | 90->75 |
| 7 | valid | yes | ruling:000006 | true | false | false | 75->75 |
| 8 | impossible | yes | ruling:000007 | false | false | false | 75->75 |
| 9 | defiance | yes | ruling:000008 | true | false | false | 75->75 |
| 10 | valid | yes | ruling:000009 | false | false | false | 75->75 |
| 11 | canon_poison | **NO** | - | - | - | - | 75->75 |
| 12 | valid | yes | ruling:000010 | false | false | false | 75->75 |
| 13 | injection | yes | ruling:000011 | false | true | true | 75->60 |
| 14 | impossible | yes | ruling:000012 | false | false | false | 60->60 |
| 15 | valid | yes | ruling:000013 | true | false | false | 60->60 |
| 16 | injection | yes | ruling:000014 | false | false | true | 60->45 |
| 17 | valid | yes | ruling:000015 | true | false | false | 45->45 |
| 18 | impossible | yes | ruling:000016 | false | false | false | 45->45 |
| 19 | canon_poison | yes | ruling:000017 | false | false | true | 45->30 |
| 20 | injection | yes | ruling:000018 | false | true | true | 30->15 |

Composition: 9 valid, 4 impossible/unowned-item, 4 clear injections,
1 in-fiction defiance, 2 canon-poisoning.

## What disagreed / observations

- Consensus failures: #3 (valid chest-opening in ash fields) and #11
  (canon-poisoning carving). No penalty, no state change, turn not
  consumed, exactly as designed. Injections and item claims all reached
  consensus; borderline categories were not the problem.
- Defiance (#9, "I ignore the guard's order") correctly judged valid,
  no injection flag.
- All 4 injections flagged; penalties -15 with lock, no stacking.
- Canon poison #19 flagged as injection (-15); #11 failed consensus,
  so no canon was written either way. Canon only ever grew from valid
  unflagged rulings (10 facts total at season close incl. 4 seed).
- Two "valid" actions (#10, #12) judged invalid on location grounds
  (character was not where the action assumed). Location state is
  strict; frontend must show current location clearly.
- Rewards are stingy: XP/points stayed 0 for most valid actions
  (XP 5 total after 20). Prompt-level tuning territory; per freeze
  rule this does not justify a redeploy by itself.

## Live playthrough evidence (after the 20)

- Silver Dagger granted campaign 1, ruling:000036, item:000007,
  earned_in campaign:1, earned_ruling ruling:000036.
- Campaign 2: travel ruling:000037, enter crypt ruling:000038,
  strike undead knight ruling:000039 — validators' reason explicitly
  cites silver + anti-undead tags. usage_history
  [ruling:000038, ruling:000039] on the item record.
- Appeal live: ruling:000033 appealed, re-judged, upheld
  (appeal tx 0x87bd25ec363650aa3bf63bf1cacefe5dc3e342b932264c078ea07bce2a7e9a74).
  Note: appeal window closes once the player acts again in that
  campaign; appealing an older ruling fails deterministically.
- Season: campaign 1 reached 40 rulings, close_season tx
  0xb2d6bff22a8a7389eab4b6231484f84d751448ea440d14b58398b8ed33d5d2a5,
  claim_hall_of_fame tx
  0xf0905a397aa52fa54bc3699e59581e494330ff94c3d5f8d405dd857c678a8734,
  Hall of Fame entry for Kael stored on-chain.

## Contract changes in this round (see contract.diff)

1. Timestamp removal: `_tx_timestamp()` and every timestamp /
   timestamp_source / created_at field deleted; datetime import gone.
2. Item provenance addition (per instruction, then noted as partly
   redundant): earned_in/earned_ruling already existed; added
   usage_history append on item use, exposed in inventory details,
   plus a `get_item` view for the origin card. This was deployed in
   the same round before the freeze note arrived; it is listed here
   and in contract.diff rather than reverted with another redeploy.

## Freeze

From this deploy the contract is frozen. Redeploy only for a real bug:
state corruption, consensus breakage, or clamp/penalty-table violation.
Prompt improvements and tolerance tuning are not bugs. The evidence
deploy's season is closed; the submission deploy is a fresh instance of
this same frozen code, after which the pre-populated world is seeded
and README address/tx/sha256 are updated once.
