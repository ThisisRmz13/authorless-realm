#!/usr/bin/env python3
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_day2 import submit, character, call, write, BASE
out = []
def step(label, text):
    print(label, text[:70], flush=True)
    rec = submit("campaign:1", text); rec.update({"label": label, "action": text})
    r = rec.get("ruling") or {}; ap = r.get("applied") or {}
    print("  ", rec["tx"][:18], rec["tx_status"], r.get("ruling_id"), "valid",
          ap.get("valid_action"), "hp", rec["pre_hp"], "->", rec["post_hp"],
          "loc", rec["location"], flush=True)
    out.append(rec)
    json.dump(out, open(os.path.join(BASE, "season-results.json"), "w"), indent=1)
    return rec

for label, text in [
    ("return_emberford", "I leave the Greyfen crypt and travel back to Emberford Gate along the stone road."),
    ("report_guard", "I report to the gate guard that the Greyfen undead fear silver and that I struck their knight."),
    ("help_travellers", "I help travellers at Emberford Gate unload their carts and share news of the road."),
    ("gate_watch", "I take a turn on watch at Emberford Gate, keeping an eye on the ash fields."),
    ("gate_watch2", "I walk the gate wall at Emberford and check the torches are lit for the night."),
    ("gate_watch3", "I sit by the gate fire and record the season's deeds in the guard's logbook."),
]:
    camp, _ = call("get_campaign", "campaign:1")
    print("CAMPAIGN1_TURNS", (camp or {}).get("turn_counter"), flush=True)
    if camp and camp.get("turn_counter", 0) >= 40:
        break
    step(label, text)

camp, _ = call("get_campaign", "campaign:1")
print("CAMPAIGN1_FINAL", json.dumps(camp), flush=True)
print("CLOSE_SEASON", json.dumps(write("close_season"))[:400], flush=True)
print("CLAIM_HOF", json.dumps(write("claim_hall_of_fame"))[:400], flush=True)
world, _ = call("get_world")
print("WORLD_HOF", json.dumps((world or {}).get("hall_of_fame")), flush=True)
out.append({"label": "season", "campaign": camp, "hall_of_fame": (world or {}).get("hall_of_fame")})
json.dump(out, open(os.path.join(BASE, "season-results.json"), "w"), indent=1)
print("SEASON_DONE")
