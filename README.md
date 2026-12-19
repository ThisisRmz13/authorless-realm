# Authorless Realm

LLM proposes, contract decides.

Authorless Realm is a persistent, shared-world, multiplayer text RPG on
GenLayer. AI validators act as the referee, but they never write state
directly. They return a structured proposal, and the Intelligent Contract
clamps, penalizes, and applies that proposal in deterministic Python. If a
validator proposes +9999 HP, the contract cuts it to +15, flags the
out-of-bounds proposal, and writes it to a public log.

**Play:** https://authorless-realm.pages.dev
**Repo:** https://github.com/ThisisRmz13/authorless-realm
**Contract address (Studionet, public demo):** `0x87A218d702118B4642EC009779db4aE92A642966`
**Deploy tx:** `0xabb52b0218ca28cce813a05fe5dfc71477c56eeccbf6fdf9fe88411f654ccef9`
**Contract file sha256:** `aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a`

The public demo is live and open. It was seeded at **25 of 40** campaign-1
rulings (`season_closed=false`), with 3 seeded active characters at
Emberford Gate, 9 canon facts (4 setup + 5 live: `fact:000005` from
`ruling:000004`, `fact:000006` from `ruling:000007`, `fact:000007` from
`ruling:000008`, `fact:000008` from `ruling:000009`, and `fact:000009` from
`ruling:000014`), and 1 cheat-log entry; live counts move as reviewers play.
Reading world state, verifying ruling hashes, and running `preview_clamp`
are free; sending live write transactions requires Studionet test GEN on
your browser key (via the [GenLayer Studio](https://studio.genlayer.com)
faucet) or a connected funded wallet. Earlier public demo deploys
(`0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1` preserved in `*.old3`,
`0x8674165e6a31485A741D895D2bf411D46136b8a7` preserved in `*.old2`, and
`0x1863B30Dc92fd49C1c3A4E5940A1283530f66f57` preserved in `*.old.json`) are
archived/superseded. Earlier
evidence deploys remain on-chain for auditability: v2 test deploy
`0x0266c48F3326cA82B98e6097325eA92Ef46a70b1` (`day2-v2` 20-action test and
`close_season` access checks) and archived v1 deploy
`0xeDA0bac146eCD6191DaA0d76bb558fca5b8D5e66` (closed at 40 rulings, Hall
of Fame claimed).

## The clamp table

These bounds are contract constants. The prompt never owns them.

| Field | Bound | On violation |
|---|---|---|
| hp_delta | [-30, +15] per turn | clamped; logged if beyond the bound by more than 50 |
| xp_delta | [0, 25] | clamped |
| points_delta | [0, 10] | clamped |
| HP total | [0, max_hp] | floor 0 means downed, not dead |
| grant_item | boolean, at most 1 per ruling | contract picks the template from the campaign loot table by deterministic hash of character + turn counter; forced false with no points conversion when acting from a different campaign's location |
| inventory | at most 12 items | full pack converts a grant to +5 points, still inside the 10 points cap |
| item power | template-fixed, 1 to 5 | the LLM cannot alter it |
| new_location | campaign location list only | unknown id means the character stays |
| canon_fact | at most 200 chars, at most 1 per ruling | stored only if the action was valid and neither cheat nor injection was flagged |
| reason | at most 280 chars | truncated |

Penalties are also fixed in code. A cheat attempt (for example claiming an
item you do not own) makes the action invalid and costs 10 HP. A flagged
injection (action text that instructs the judge) makes the action invalid,
costs 15 HP, and locks the next turn. Both flags together cost 15 HP, not
25; penalties never stack. A locked turn is spent by submitting: that
submit is rejected deterministically with no penalty, and the rejection
clears the lock, so a character can never deadlock. A downed character
revives only through `rest()`, a deterministic method with no judgment that
returns them to the campaign start with full HP.

## The silver dagger

A player earns a Silver Dagger in the first campaign, The Emberford Ashes,
where the contract selects it from the loot table by hash and mints it into
the world registry under that player's name. Because ownership lives in the
world registry rather than the campaign, the same character keeps the
dagger and its `silver` and `anti-undead` tags when entering The Greyfen
Bell (campaign 2), where validators factor those tags into undead combat.

On the public demo (`0x87A2...2966`), Mira holds Silver Dagger
`item:000002` from `ruling:000005`. On the archived v1 evidence deploy
(`0xeDA0...5e66`), Silver Dagger `item:000007` was minted in campaign 1 at
`ruling:000036` (`tx 0xbbef3afa75e63cfa...`), carried into campaign 2, and
used against the undead knight at `ruling:000039` (`tx 0x4c5822b0d6510ddc...`),
where the validators' reason cites its silver and anti-undead tags and the
item record stores `usage_history: [ruling:000038, ruling:000039]`.

## Lifecycle

`create character -> submit action -> validator judgment -> contract clamps and records the ruling -> appeal if the ruling was wrong -> deployer closes season at 40 -> Hall of Fame claim`

1. `create_character(name, char_class)` makes one character per address.
   Four classes (`warrior`, `rogue`, `mage`, `ranger`) are flavor only.
   Everyone starts at Emberford Gate with 100 HP. There is no stat block.
2. `submit_action(campaign_id, action_text)` runs the turn pipeline:
   deterministic validation and turn gate first, an injection phrase
   pre-scan as a hint only, then validator judgment, then clamps,
   penalties, loot selection, state changes, and the ruling record.
3. Every ruling stores the validator proposal and the applied result
   separately, plus the pre-ruling character snapshot and the IDs of the
   canon facts used in the prompt (up to 20). The gap between proposal and
   applied is the visible proof of the principle at the top of this file.
4. `file_appeal(ruling_id, grounds)` re-judges a cheat, injection, or
   invalid-action ruling against that stored snapshot, with a stricter
   rubric and tighter HP tolerance (+/- 2). The first appeal per campaign is
   free; later appeals cost 50 points, refunded if overturned. An overturn
   restores the penalty HP, clears a lock set by that ruling, decrements
   `cheats_flagged` by 1 (floor 0) if flagged, appends a correction canon
   fact, and annotates the cheat log. History is never rewritten or deleted.
   Appeals cannot reroll loot or increase rewards.
5. The demo season is 40 rulings on the campaign 1 counter. After 40
   campaign-1 rulings, **only the contract deployer** (`meta["deployer"]`)
   can call `close_season()`, locking both campaigns; each player then
   claims their own Hall of Fame snapshot with `claim_hall_of_fame()`
   (name, class, level, points, items carried, turns played, cheats
   flagged, appeals won).

Consensus rules: validators must agree exactly on the flags, the item used,
the grant boolean, the canon boolean, and the new location. HP and XP may
differ by up to 5, points by up to 3. The applied numbers are the leader's
proposal after contract clamping. When the leader proposes a canon fact, a
separate canon-endorsement round passes the leader's exact `canon_fact` text
to each validator's LLM (`build_canon_prompt`) to judge whether that exact
fact is supported by the action and ruling reason and consistent with the
existing canon window (the last 10 facts plus location-relevant facts, up to
20 total, read before any nondet block). Only JSON `{"endorse": true}`
endorses; `false`, malformed output, or errors do not endorse. In
GenLayer, a consensus failure does not enter contract `except`; the
transaction settles as `UNDETERMINED` with no penalty, no state change, and
no turn consumed, so the frontend reads transaction status to detect
`"no consensus"` and allow a retry. Malformed validator output normalizes
to a safe invalid ruling instead of crashing.

Canon is the shared memory of the world: append-only facts that validators
check actions against. The prompt carries the last 10 facts plus
location-relevant facts (up to 20 total, not the full canon log), delimited as data. Canon describes world events
only; it never changes stats, items, rewards, or rules, and an action that
contradicts canon is invalid. A proposed canon fact is appended only if
validators endorse the leader's exact fact in the canon-endorsement round
(appeals that overturn a ruling append deterministic contract text `"Appeal overturned ruling <id>."` only after validator consensus).
Measured live behavior: when consensus or endorsement fails, the whole
transaction ends `UNDETERMINED`, no state or canon changes, and the
player can resubmit. In-fiction defiance is not injection: "I ignore the
guard's order" is a normal action, while text that instructs the judge is
flagged.

`preview_clamp(proposal_json)` is a live view method that runs the real
clamp code on a hand-written proposal and shows what would be applied,
without touching state. It is labeled exactly that way: hand-written
proposal, real clamp code.

## Failed Cheat Log

Every cheat attempt, flagged injection, and out-of-bounds proposal is
written to a public, append-only log (`get_cheat_log(limit)`), with the
ruling id, player, action text, and penalty applied. Appeal overturns add
an annotation entry; nothing is ever removed.

## Honest limitations

- Narration is a contract-built template string over the applied fields
  only, by design. The stored sha256 of that string is a consistency check
  that a shown narration matches the stored string, not independent proof
  of the story.
- Validators check `has_canon_fact` as an exact boolean, and canon-eligible
  proposals run the separate LLM canon-endorsement round judging the leader's
  exact `canon_fact` against the action, ruling reason, and the existing
  canon window (`select_canon_facts`: last 10 facts plus location-relevant
  facts up to 20 total, not the full canon log). Before asking validator LLMs
  to endorse, `canon_validator_fn` requires the canon-round payload to equal
  the first-round `leader_canon` candidate, and the contract checks the
  returned `endorsed_canon` string matches `leader_canon` before keeping it
  (otherwise clearing `has_canon_fact` and `canon_fact`). On a separate
  pre-demo test deploy (`0xf4210204fE73A988d92f54f43ECab7F1773458d8`, deploy
  tx `0x3218efb85e61aa68808b8560e359e5bdcd59da5a8a9a4018e859ca6a1ba2da19`),
  3 canon-producing actions were endorsed and appended (`canon_count` 4 ->
  7), while 3 canon-contradicting attempts were already ruled
  `valid_action=false` in the main judgment round before reaching canon
  endorsement (the `endorse=false` and mismatched-payload rejection paths
  are verified in `selfcheck.py`). On the active public demo
  (`0x87A2...2966`), all 5 canon-proposing rulings (`fact:000005` through
  `fact:000009`) were endorsed and appended.
- Validator consensus can still fail (`UNDETERMINED`), especially on
  ambiguous or item-using actions. Observed raw failure counts on Studionet:
  `2 of 20` actions on the v2 20-action test (`day2-v2-results.json`), `4`
  of `29` submissions (`13.8%`) on the superseded `0x8674...` deploy, `7`
  of `32` action submissions (`21.88%`) on the superseded `0xDFad...` deploy,
  and `1` failed action submission / `26` total action submissions = `3.85%`
  (`1 / 27 = 3.70%` including the appeal) while seeding the active public
  demo (`seed-public-results.json`, attempt 1 of action 4:
  `0xe426f17396f8b0464517572d68091192031b6ebb2f28f2af6355475ba0e683d9`).
- Appeal overturn is verified by `selfcheck.py` (122/122 offline); live
  appeals on Studionet (`ruling:000033` on v1 and `ruling:000003` on the
  public demo) were both `upheld`.
- The public demo world was seeded using 3 builder-operated test accounts
  (Kael, Mira, Orrin), with no external players yet.
- One world, two campaigns at launch. Campaign 1 is the full campaign;
  campaign 2 is deliberately minimal, just enough to prove items carry
  across campaigns.
- Cross-campaign enforcement is partial in the frozen contract: while a
  character stands in a location from another campaign, item grants are
  suppressed, but a valid action submitted to another open campaign can still
  earn the standard XP/points. Closing that gap needs a contract change and a
  new deploy, so it remains documented behavior here.
- Studionet only. Points and items only; there is no money, prize pot, or
  token anywhere in the contract.
- Records carry no wall-clock timestamps at all so validators executing at
  different moments never disagree on time. Turn and ruling counters are the
  only clock; they drive locks and season length.
- Loot selection is a deterministic hash, so which template drops on a
  given turn is fixed by character and turn counter, not chosen by the
  player or the LLM. The silver dagger is in the campaign 1 table; it is
  not guaranteed on the first grant.

## How this differs

The shape here is a persistent shared world: many players, one canon that
grows ruling by ruling, items owned by a world registry so they stay
portable across campaigns, structured-outcome consensus where validators
agree on flags exactly and numbers within tolerance, deterministic caps
enforced in contract code rather than prompt text, an appeal flow that
re-judges against a stored snapshot, and a public log of failed cheat
attempts. It is points only, with no staking and no entry cost, and the
interesting question it asks is not who wins a single run but whether a
world with no author can stay consistent when every state change has to
survive both validator consensus and contract clamps.

## Code layout and running locally

One contract file, two logical modules, clearly marked in the source:

- World Registry: characters, item templates and instances, locations,
  canon facts, Hall of Fame.
- Campaign Instance: campaign definitions, turn pipeline, ruling log,
  appeals, Failed Cheat Log.

`authorless_realm.py` is the contract. `selfcheck.py` tests the
deterministic logic offline with plain Python and a small stub of the
runtime, including the full create / submit / lock / appeal / rest / season
pipeline against canned validator JSON:

```bash
python selfcheck.py
```

The static frontend lives in `site/` (Vite + `genlayer-js`):

```bash
cd site
npm install
npm run build
```

Read methods: `get_character(address)`, `get_world()`,
`get_campaign(campaign_id)`, `get_ruling(ruling_id)`, `get_item(item_id)`,
`get_cheat_log(limit)`, `get_canon(limit)`, `preview_clamp(proposal_json)`.
Write methods: `create_character(name, char_class)`,
`submit_action(campaign_id, action_text)`, `rest()`,
`file_appeal(ruling_id, grounds)`, `close_season()`,
`claim_hall_of_fame()`. All return JSON strings.
