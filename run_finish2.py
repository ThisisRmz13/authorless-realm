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
          rec["pre_hp"], "->", rec["post_hp"], "loc", rec["location"],
          "inv", rec["inventory"], "reason",
          ((r.get("proposal") or {}).get("reason") or "")[:200], flush=True)
    out.append(rec)
    json.dump(out, open(os.path.join(BASE, "finish2-results.json"), "w"), indent=1)
    return rec

print("APPEAL ruling:000033", flush=True)
res = write("file_appeal", "ruling:000033",
            "Kael had already reached the Wight Barrow in earlier rulings and "
            "returned to the gate; the journey back is established travel, and "
            "fighting a guardian shade with his Iron Mace is in-world. Please re-judge.")
print("APPEAL_TX", json.dumps(res)[:600], flush=True)
out.append({"label": "appeal_33", "tx": res})
ruling, _ = call("get_ruling", "ruling:000033")
print("RULING33_AFTER", json.dumps(ruling)[:700], flush=True)
out.append({"label": "ruling33_after_appeal", "ruling": ruling})

step("travel_ash", "campaign:1",
     "I leave Emberford Gate and walk into the ash fields, following the old road.")
step("travel_bridge", "campaign:1",
     "I cross the burned bridge carefully and continue toward the Ember Chapel.")
rec = step("silver_turn36", "campaign:1",
     "From the chapel I climb to the wight's barrow, enter its inner chamber, "
     "and open the burial chest inside, taking what lies within.")
ch = character()
silver = [d for d in ch.get("inventory_details", []) if d["template_id"] == "tpl:silver-dagger"]
print("SILVER", json.dumps(silver), "HP", ch.get("hp"), "LOC", ch.get("location_id"), flush=True)
if silver:
    step("c2_silver_use", "campaign:2",
         "I travel to Greyfen, enter the crypt, and strike the undead knight "
         "with my Silver Dagger, aiming for the gap in its rusted armour.")
    item, _ = call("get_item", silver[0]["item_id"])
    print("ITEM_PROVENANCE", json.dumps(item), flush=True)
    out.append({"label": "item_provenance", "item": item})
print("CHARACTER_FINAL", json.dumps(character())[:700], flush=True)
json.dump(out, open(os.path.join(BASE, "finish2-results.json"), "w"), indent=1)
print("FINISH2_DONE")
