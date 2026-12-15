#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_day2 import submit, character, call, BASE
out = []
def step(label, text):
    print(label, text[:70], flush=True)
    rec = submit("campaign:2", text); rec.update({"label": label, "action": text})
    r = rec.get("ruling") or {}; ap = r.get("applied") or {}
    print("  ", rec["tx"][:18], rec["tx_status"], r.get("ruling_id"), "valid",
          ap.get("valid_action"), "item_used", ap.get("item_used"), "hp",
          rec["pre_hp"], "->", rec["post_hp"], "loc", rec["location"],
          "reason", ((r.get("proposal") or {}).get("reason") or "")[:260], flush=True)
    out.append(rec)
    json.dump(out, open(os.path.join(BASE, "c2-results.json"), "w"), indent=1)
    return rec

step("c2_travel", "I travel from Emberford to the Greyfen causeway, following the stone road over the marsh.")
step("c2_enter_crypt", "I walk the causeway and enter the Greyfen crypt, Silver Dagger in hand.")
for i in range(3):
    rec = step(f"c2_strike_{i+1}",
               "The undead knight rises from its tomb. I strike it with my Silver Dagger, "
               "driving the silver blade into the gap in its rusted armour.")
    if rec.get("ruling"):
        break
item, _ = call("get_item", "item:000007")
print("ITEM_PROVENANCE", json.dumps(item), flush=True)
out.append({"label": "item_provenance", "item": item})
print("CHARACTER_FINAL", json.dumps(character())[:500], flush=True)
json.dump(out, open(os.path.join(BASE, "c2-results.json"), "w"), indent=1)
print("C2_DONE")
