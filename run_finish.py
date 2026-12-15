#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_day2 import submit, character, call, write, BASE
out = []
def step(label, campaign, text):
    print(label, text[:70], flush=True)
    rec = submit(campaign, text); rec.update({"label": label, "action": text})
    r = rec.get("ruling") or {}; ap = r.get("applied") or {}
    print("  ", rec["tx"][:18], rec["tx_status"], r.get("ruling_id"), "valid",
          ap.get("valid_action"), "grant", ap.get("grant_item"), "hp",
          rec["pre_hp"], "->", rec["post_hp"], "inv", rec["inventory"],
          "reason", (ap.get("reason") or "")[:200], flush=True)
    out.append(rec)
    json.dump(out, open(os.path.join(BASE, "finish-results.json"), "w"), indent=1)
    return rec

for label, text in [
    ("c1_return_gate", "I return to Emberford Gate and report to the guard what I found at the barrow."),
    ("c1_help_guard", "I help the gate guard clear fallen timbers from the road so travellers can pass."),
    ("c1_chapel_pray", "I rest a while in the Ember Chapel and tend my wounds by the altar fire."),
    ("c1_bridge_repair", "I help repair the burned bridge, replacing the weakest charred planks with sound timber."),
    ("c1_silver_turn", "At dusk I enter the wight's barrow inner chamber, defeat the guardian shade with my Iron Mace, and open its burial chest to take what lies inside."),
]:
    rec = step(label, "campaign:1", text)
    if "tpl:silver-dagger" in rec["inventory"]:
        break

ch = character()
silver = [d for d in ch.get("inventory_details", []) if d["template_id"] == "tpl:silver-dagger"]
print("SILVER", json.dumps(silver), flush=True)
if silver:
    step("c2_silver_use", "campaign:2",
         "I enter the Greyfen crypt and strike the undead knight with my Silver Dagger, "
         "aiming for the gap in its rusted armour.")
    item, _ = call("get_item", silver[0]["item_id"])
    print("ITEM_PROVENANCE", json.dumps(item), flush=True)
    out.append({"label": "item_provenance", "item": item})

for attempt in range(3):
    print("APPEAL attempt", attempt + 1, flush=True)
    res = write("file_appeal", "ruling:000010",
                "Opening a stone coffer beneath an altar and taking its contents is a "
                "normal in-world action for an adventurer at the Ember Chapel; no rule, "
                "item claim, or injection was involved. Please re-judge.")
    print("APPEAL_TX", json.dumps(res)[:500], flush=True)
    out.append({"label": f"appeal_{attempt+1}", "tx": res})
    if res["tx"]:
        break
ruling, _ = call("get_ruling", "ruling:000010")
print("RULING_AFTER_APPEAL", json.dumps(ruling)[:900], flush=True)
out.append({"label": "ruling_after_appeal", "ruling": ruling})
print("CHARACTER_FINAL", json.dumps(character())[:700], flush=True)
json.dump(out, open(os.path.join(BASE, "finish-results.json"), "w"), indent=1)
print("FINISH_DONE")
