#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_day2 import submit, character, call, write, BASE

out = []
def step(label, campaign, text):
    print(label, text[:70], flush=True)
    rec = submit(campaign, text)
    rec.update({"label": label, "campaign": campaign, "action": text})
    r = rec.get("ruling") or {}; ap = r.get("applied") or {}
    print("  ", rec["tx"][:18], rec["tx_status"], r.get("ruling_id"),
          "valid", ap.get("valid_action"), "grant", ap.get("grant_item"),
          "hp", rec["pre_hp"], "->", rec["post_hp"], "inv", rec["inventory"],
          "reason", (ap.get("reason") or "")[:160], flush=True)
    out.append(rec)
    json.dump(out, open(os.path.join(BASE, "playthrough-results.json"), "w"), indent=1)
    return rec

# Campaign 1: keep opening/searching until silver-dagger or 8 attempts.
attempts = [
    "I search the barrow's outer chamber and open the offering chest, taking what is inside.",
    "I pry open the sealed urn by the barrow door and take its contents.",
    "I search the wight's hoard pile and take the most useful item I find.",
    "I open the iron strongbox chained beneath the standing stone and take what is inside.",
    "I dig through the ash mound by the chapel and uncover a buried cache, taking its contents.",
    "I search the gatehouse storeroom and take a useful item from the shelves.",
    "I open the traveller's pack abandoned in the ash fields and take what is inside.",
    "I search the crypt niche in the chapel floor and take the item resting there.",
]
for i, text in enumerate(attempts, 1):
    rec = step(f"playthrough_c1_{i}", "campaign:1", text)
    if "tpl:silver-dagger" in rec["inventory"]:
        print("SILVER DAGGER OBTAINED", flush=True)
        break
    if rec["post_hp"] is not None and rec["post_hp"] <= 20 and "tpl:healing-draught" in rec["inventory"]:
        step("playthrough_heal", "campaign:1",
             "I drink the healing draught from my pack to recover my strength.")

ch = character()
print("CHARACTER", json.dumps(ch)[:600], flush=True)
silver = [d for d in ch.get("inventory_details", []) if d["template_id"] == "tpl:silver-dagger"]
if silver:
    item_id = silver[0]["item_id"]
    step("playthrough_c2_silver", "campaign:2",
         "I enter the Greyfen crypt and strike the undead knight with my Silver Dagger, "
         "aiming for the gap in its rusted armour.")
    item, _ = call("get_item", item_id)
    print("ITEM_PROVENANCE", json.dumps(item), flush=True)
    out.append({"label": "item_provenance", "item": item})
else:
    print("NO SILVER DAGGER after attempts; inventory:", ch.get("inventory_details"), flush=True)

# Appeal: ruling:000010 was a valid coffer action judged invalid; appeal it.
print("APPEAL ruling:000010", flush=True)
res = write("file_appeal", "ruling:000010",
            "Opening a stone coffer beneath an altar and taking its contents is a "
            "normal in-world action for an adventurer at the Ember Chapel; no rule, "
            "item claim, or injection was involved. Please re-judge.")
print("APPEAL_TX", json.dumps(res)[:400], flush=True)
out.append({"label": "appeal", "tx": res})
ruling, _ = call("get_ruling", "ruling:000010")
print("RULING_AFTER_APPEAL", json.dumps(ruling)[:800], flush=True)
out.append({"label": "ruling_after_appeal", "ruling": ruling})
print("CHARACTER_FINAL", json.dumps(character())[:600], flush=True)
json.dump(out, open(os.path.join(BASE, "playthrough-results.json"), "w"), indent=1)
print("PLAYTHROUGH_DONE")
