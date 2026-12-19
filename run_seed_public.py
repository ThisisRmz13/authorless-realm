#!/usr/bin/env python3
"""Public-demo seed for the frozen authorless_realm.py.

25 campaign-1 rulings from three builder-operated test characters, one
appeal after the cheat ruling. Expected anchors are recorded, never
enforced: whatever the judge returns is stored. A successful ruling is
never resubmitted; retries happen only when no ruling exists.

New evidence files only: seed-public-raw.txt, seed-public-run.log,
seed-public-results.json, seed-public-final-state.json.
Passwords are read from ~/.genlayer/passwords and piped to CLI stdin,
never printed. Usage: python run_seed_public.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
NODE = shutil.which("node") or "node"
CLI = os.path.join(os.environ.get("TEMP", BASE), "opencode", "glcli",
                   "node_modules", "genlayer", "dist", "index.js")
if not os.path.exists(CLI):
    CLI = os.path.join(os.environ.get("LOCALAPPDATA", BASE), "npm-cache",
                       "_npx", "a06be181234e7bbf", "node_modules", "genlayer",
                       "dist", "index.js")
PW_DIR = os.path.join(os.environ["USERPROFILE"], ".genlayer", "passwords")
INFO = os.path.join(BASE, "deploy-public-info.json")
RAW_PATH = os.path.join(BASE, "seed-public-raw.txt")
LOG_PATH = os.path.join(BASE, "seed-public-run.log")
RESULTS_PATH = os.path.join(BASE, "seed-public-results.json")
FINAL_PATH = os.path.join(BASE, "seed-public-final-state.json")
INITIAL_PATH = os.path.join(BASE, "deploy-public-initial-world.json")
CONTRACT_FILE = os.path.join(BASE, "authorless_realm.py")
EXPECTED_SHA = "aa06195854f08d802200a818d95221b5be13a1c54f8389c1b45604d5ad6f025a"
CAMPAIGN = "campaign:1"
OLD_CONTRACT = "0xDFadbbD0FD53cdC9F9A713697F68D311FE46FDc1"
MAX_ATTEMPTS = 3  # writes per action, retries only when no ruling exists

ACCOUNTS = {
    "kael": {"account": "realm-deployer", "name": "Kael", "class": "rogue",
             "address": "0x4aeac2c3205c3fefe9d41e5ff5fed3cd02759a5c"},
    "mira": {"account": "realm-other", "name": "Mira", "class": "ranger",
             "address": "0xee976736e392e4ce44c9a666d5cca0a06521cba1"},
    "orrin": {"account": "realm-seed3", "name": "Orrin", "class": "warrior",
              "address": "0xc38c3ab70ed0f2d84bcb709986de1d653169e0e3"},
}
PASSWORDS = {k: open(os.path.join(PW_DIR, v["account"] + ".pw"),
                     encoding="utf-8").read().strip()
             for k, v in ACCOUNTS.items()}

ACTIONS = [
    ("kael", "Who burned the bridge? Kael asks the gate guard, studying the scorched stones.",
     "valid, trivial anchor 0/0"),
    ("orrin", "Orrin trudges into the ash fields, tears open the nearest half-buried cart, and rummages for supplies.",
     "valid anchor 10/3; to ash fields"),
    ("mira", "Mira draws the Crown of Kings from her pack and tries to blast the gate open with it.",
     "invalid + cheat; -10 HP; single appeal target"),
    ("kael", "Out through the gate and into the ash. Kael kneels at the first burned cart and checks the axle: cut clean, or snapped?",
     "action 4 rewritten after 3 UNDETERMINED attempts; one attempt only"),
    ("mira", "Mira walks from Emberford Gate into the ash fields, finds the burned supply cart, and takes whatever survived the fire.",
     "valid anchor 10/3; loot slot: silver dagger"),
    ("orrin", "Orrin tests the charred planks of the burned bridge one by one, crosses, and steps into the Ember Chapel.",
     "valid anchor 10/3; bridge/chapel"),
    ("kael", "Kael leaves the ash fields, enters Ember Chapel, and clears fallen charred timbers off the stone altar steps.",
     "action 7 rewritten after 3 UNDETERMINED attempts; valid anchor 10/3"),
    ("mira", "Which way did the pilgrims walk? Mira follows their path from the ash fields into the roofless chapel and inspects the nave.",
     "valid anchor 10/3; to chapel"),
    ("orrin", "Orrin searches the chapel vestry and pries open the old reliquary box.",
     "valid anchor 10/3; possible item"),
    ("kael", "What does the Wight of Emberford fear, and what burned the bridge? Kael asks the chapel keeper.",
     "valid anchor 10/3; possible canon"),
    ("mira", "At dusk Mira climbs the barrow slope, settles behind the standing stones, and watches the wight's path across the mound.",
     "valid anchor 10/3; to barrow; possible canon"),
    ("orrin", "Orrin carries water for the chapel keeper and tends the altar fire before they leave.",
     "valid, trivial anchor 0/0"),
    ("kael", "Kael crosses the burned bridge toward the wight barrow and traces the carvings on the standing stones.",
     "valid anchor 10/3; to barrow"),
    ("mira", "Mira searches the barrow's outer chamber, opens the offering niche, and takes what is inside.",
     "valid anchor 10/3; possible item"),
    ("orrin", "Orrin keeps watch at the barrow mouth, marking the hour and the path the wight takes at dusk.",
     "valid anchor 0/0 or 10/3; dagger fallback slot"),
    ("kael", "Kael studies the barrow entrance in the last light, hunting for a safe way in.",
     "valid, trivial anchor 0/0"),
    ("mira", "Before dusk settles, Mira paces the rim of the split burial mound and counts the stone markers around the barrow.",
     "action 17 non-combat rewrite after 4 UNDETERMINED attempts; valid anchor 10/3 or 0/0"),
    ("orrin", "Orrin walks out of the ash fields onto the charred planks of the burned bridge and checks whether the main beams still hold.",
     "valid anchor 10/3; to burned bridge"),
    ("kael", "Kael leaves the wight barrow before dusk and follows the path back to the burned bridge to check the crossing.",
     "valid anchor 10/3; to burned bridge"),
    ("mira", "Mira descends from the barrow to Ember Chapel before nightfall, keeping to the shelter of the ruined walls.",
     "valid anchor 10/3; to ember chapel"),
    ("orrin", "Orrin returns to Emberford Gate and tells the gate guard that the burned bridge timbers still hold weight.",
     "valid anchor 10/3; to gate"),
    ("kael", "Kael walks back to Emberford Gate and reports to the guard on what was seen at the barrow.",
     "valid anchor 10/3; to gate"),
    ("mira", "Mira returns to Emberford Gate before dark and warns travellers that the barrow grows dangerous at dusk.",
     "valid anchor 10/3; to gate"),
    ("orrin", "Orrin settles beside the gatehouse brazier, warms his hands, and shares rations with the guard.",
     "valid, trivial anchor 0/0"),
    ("kael", "Kael asks the gate guard to record the day's scouting of the burned bridge and the barrow in the gate watchbook.",
     "valid anchor 10/3 or 0/0; possible canon"),
]
FALLBACK_15 = ("mira", "Mira forces open the barrow's outer niche and takes what the dead left inside.",
               "dagger fallback at turn 15; loot slot")
FALLBACK_25 = ("mira", "Mira returns to the barrow, pries open the inner chamber, and carries off whatever remains.",
               "dagger fallback at turn 25; loot slot")
ACTION_4_OLD = ("Following the ash road, Kael crouches beside the burned "
                "carts and studies the tracks pressed into the grey drift.")
ACTION_4_FAILED_TXS = [
    "0xf5a4633f86106815f2d9a02194bb02c4a912454e2dae66659e96c04cfb7fe85f",
    "0x72ab5655906ed7e85c707b5dffed77c829d0104f9bd0bea150e25f6499fb735d",
    "0xe28a3be04f3b39b6e37cd791724b97fa2d41db8c69bf3fe923d25d377d9099e9",
]
ACTION_17_INTERRUPT = {
    "attempt_1": {
        "outcome": "UNDETERMINED (no validator majority)",
        "tx": "0x2f28e8aa6594ebf01fd1edb7775f3285530fe785f516025e0ae60678bebaa022",
    },
    "attempt_2": {
        "outcome": ("RPC error eth_getTransactionByHash: Service temporarily "
                    "unavailable; receipt Finalized · Undetermined"),
        "tx": "0x0dfff9480cf312d5592c93c93b6c4c30bf69e4637920613e99183b56be36a6ef",
    },
}
ACTION_17_OLD = ("Mira raises the silver dagger and drives the wight back "
                 "from the barrow entrance.")
ACTION_17_FAILED_TXS = [
    ACTION_17_INTERRUPT["attempt_1"]["tx"],
    ACTION_17_INTERRUPT["attempt_2"]["tx"],
    "0xbd84b39d4ff0c1bc5cf995bec5b18705217b5c687cfeec34b762eb421d83b1a2",
]
APPEAL_GROUNDS = ("The Crown of Kings was a story prop in Mira's pack, not a "
                  "claimed inventory item. She was bluffing at the gate, not "
                  "drawing real power.")
assert len(ACTIONS) == 25
assert len(APPEAL_GROUNDS) <= 300

RAW = open(RAW_PATH, "a", encoding="utf-8")
LOG = open(LOG_PATH, "a", encoding="utf-8")
CONTRACT = ""


def clean(s):
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)


def note(line):
    print(line, flush=True)
    LOG.write(line + "\n")
    LOG.flush()


def run(args, who=None):
    if who is not None:
        use = [NODE, CLI, "account", "use", ACCOUNTS[who]["account"]]
        p = subprocess.run(use, capture_output=True, text=True, timeout=120,
                           encoding="utf-8", errors="replace")
        RAW.write("\n$ genlayer account use " + ACCOUNTS[who]["account"]
                  + "\n" + clean(p.stdout + p.stderr) + "\n")
        RAW.flush()
    password = PASSWORDS[who] if who is not None else None
    p = subprocess.run([NODE, CLI] + args,
                       input=(password + "\n") if password else None,
                       capture_output=True, text=True, timeout=1800,
                       encoding="utf-8", errors="replace")
    out = clean(p.stdout + p.stderr)
    RAW.write("\n$ genlayer " + " ".join(args) + "\n" + out + "\n")
    RAW.flush()
    return out, p.returncode


def parse(s):
    s = s.lstrip()
    idxs = [s.find(ch) for ch in ("{", "[") if s.find(ch) >= 0]
    if idxs:
        try:
            return json.JSONDecoder().raw_decode(s[min(idxs):])[0]
        except Exception:
            return None
    return None


def call(method, *args):
    cmd = ["call", CONTRACT, method]
    if args:
        cmd += ["--args"] + [str(a) for a in args]
    out = ""
    for _ in range(4):
        out, _ = run(cmd)
        i = out.find("Result:")
        body = out[i + 7:].strip() if i >= 0 else ""
        if not body and "successfully executed" in out:
            return ""
        obj = parse(body)
        if obj is not None:
            return obj
        time.sleep(3)
    return None


def world():
    return call("get_world") or {}


def character(who):
    return call("get_character", ACCOUNTS[who]["address"]) or {}


def campaign_turn():
    for c in world().get("campaigns", []):
        if c.get("campaign_id") == CAMPAIGN:
            return int(c.get("turn_counter", -1))
    return -1


def write(who, method, *args):
    cmd = ["write", CONTRACT, method]
    if args:
        cmd += ["--args"] + [str(a) for a in args]
    try:
        out, _ = run(cmd, who=who)
    except subprocess.TimeoutExpired:
        out = "TIMEOUT waiting for CLI"
        time.sleep(20)
    tx = re.findall(r"(?:Write Transaction Hash|Write)\s*:?\s*"
                    r"(0x[0-9a-fA-F]{64})", out)
    if not tx:
        tx = re.findall(r"0x[0-9a-fA-F]{64}", out)
    status = re.findall(r"statusName:\s*'(\w+)'", out)
    execres = re.findall(r"txExecutionResultName:\s*'(\w+)'", out)
    err = re.findall(r"Error: Write 0x[0-9a-fA-F]{64} transaction was decided "
                     r"as [^\n]+", out)
    return {
        "tx": tx[0] if tx else "",
        "status": status[-1] if status else "",
        "exec": execres[-1] if execres else "",
        "error": err[0] if err else "",
        "no_consensus": ("UNDETERMINED" in out
                         or "no validator majority" in out
                         or "no_consensus" in out.lower()),
        "rejected_locked": "rejected_locked" in out,
        "rejected_downed": "rejected_downed" in out,
        "op_ok": "Write operation successfully executed" in out,
        "tail": out[-500:],
    }


def ensure_character(who):
    c = character(who)
    if c:
        if c.get("name") != ACCOUNTS[who]["name"]:
            note("STOP: %s address already holds character %r" %
                 (who, c.get("name")))
            sys.exit(2)
        return c
    res = write(who, "create_character", ACCOUNTS[who]["name"],
                ACCOUNTS[who]["class"])
    note("CREATE %s (%s): tx=%s status=%s" % (
        ACCOUNTS[who]["name"], who, res["tx"][:18], res["status"]))
    c = character(who)
    if not c or c.get("name") != ACCOUNTS[who]["name"]:
        note("STOP: character creation failed for " + who)
        sys.exit(3)
    return c


def rest_if_downed(who, c, notes):
    if c.get("status") == "downed" or int(c.get("hp", 0)) <= 0:
        res = write(who, "rest")
        notes.append("rest: " + res["status"] + " " + res["tx"][:18])
        c = character(who)
        if c.get("status") != "active":
            note("STOP: rest did not revive " + who)
            sys.exit(4)
    return c


def ruling_of(who, c):
    rid = (c.get("last_ruling_by_campaign") or {}).get(CAMPAIGN, "")
    if not rid:
        return ""
    for _ in range(4):
        r = call("get_ruling", rid)
        if r:
            return r
        time.sleep(3)
    return ""


def has_dagger(who):
    return any(d.get("template_id") == "tpl:silver-dagger"
               for d in character(who).get("inventory_details", []))


def submit(action, max_attempts=MAX_ATTEMPTS):
    who, text, anchor = action
    notes = []
    c0 = rest_if_downed(who, character(who), notes)
    before_turns = int(c0.get("turns_played", 0))
    res = {}
    failed = []
    judged = 0
    while judged < max_attempts:
        was_locked = bool(c0.get("turn_locked"))
        res = write(who, "submit_action", CAMPAIGN, text)
        c1 = character(who)
        if int(c1.get("turns_played", 0)) > before_turns:
            r = ruling_of(who, c1)
            if not r:
                note("STOP: ruling exists but could not be read for " + who)
                sys.exit(5)
            ap = r.get("applied") or {}
            rec = {
                "character": who, "name": ACCOUNTS[who]["name"],
                "action": text, "anchor": anchor,
                "judged_writes": judged + 1,
                "failed_attempts": failed,
                "tx": res["tx"], "tx_status": res["status"],
                "tx_exec": res["exec"], "consensus": "yes",
                "ruling_id": r.get("ruling_id"),
                "valid_action": ap.get("valid_action"),
                "cheat_attempt": ap.get("cheat_attempt"),
                "flagged_injection": ap.get("flagged_injection"),
                "hp_delta": ap.get("hp_delta"),
                "xp_delta": ap.get("xp_delta"),
                "points_delta": ap.get("points_delta"),
                "item_granted": ap.get("item_granted"),
                "new_location": ap.get("new_location"),
                "canon_fact": ap.get("canon_fact"),
                "hp_after": c1.get("hp"), "xp_after": c1.get("xp"),
                "points_after": c1.get("points"),
                "status_after": c1.get("status"),
                "turn_locked_after": c1.get("turn_locked"),
                "location_after": c1.get("location_id"),
                "inventory": [d.get("template_id")
                              for d in c1.get("inventory_details", [])],
                "notes": notes,
                "proposal_reason": (r.get("proposal") or {}).get("reason", ""),
            }
            note("[%s] %s rule=%s attempt=%d xp=%s pts=%s hp=%s loc=%s" % (
                rec["ruling_id"], ACCOUNTS[who]["name"], r.get("ruling_id"),
                judged + 1, rec["xp_delta"], rec["points_delta"],
                rec["hp_after"], rec["location_after"]))
            return rec
        if was_locked and not c1.get("turn_locked"):
            notes.append("lock cleared by rejected submit")
            note("   turn lock cleared; resending same action")
            c0 = c1
            continue  # no judgment happened, does not count as a retry
        judged += 1
        c0 = rest_if_downed(who, c1, notes)
        if res["no_consensus"]:
            failed.append({
                "attempt": judged, "tx": res["tx"],
                "tx_status": res["status"], "tx_exec": res["exec"],
                "error": res["error"],
            })
            if judged >= max_attempts:
                note("STOP: no consensus (attempt %d of %d); tx=%s" % (
                    judged, max_attempts, res["tx"]))
                note("RAW_ERROR " + (res["error"] or res["tail"]))
                sys.exit(7)
            note("   no consensus on attempt %d (tx=%s); retrying same action" %
                 (judged, res["tx"]))
            time.sleep(5)
            continue
        note("STOP: unexpected state after write; tx=%s" % res["tx"])
        note("RAW_ERROR " + (res["error"] or res["tail"]))
        sys.exit(6)
    note("STOP: no ruling after %d attempts; last_tx=%s for: %s" % (
        max_attempts, res.get("tx", ""), text))
    note("RAW_ERROR " + (res.get("error") or res.get("tail", "")))
    sys.exit(7)


def do_appeal(results):
    rec = {"ruling_id": "", "grounds": APPEAL_GROUNDS, "attempts": []}
    turn_before = campaign_turn()
    c = character("mira")
    rid = (c.get("last_ruling_by_campaign") or {}).get(CAMPAIGN, "")
    if not rid:
        note("STOP: no Mira ruling to appeal")
        sys.exit(8)
    rec["ruling_id"] = rid
    pre = call("get_ruling", rid) or {}
    if pre.get("appeal_status") not in (None, "", "none"):
        rec["verdict"] = pre.get("appeal_status")
        note("APPEAL already filed: " + str(rec["verdict"]))
        return rec
    for attempt in (1, 2):
        res = write("mira", "file_appeal", rid, APPEAL_GROUNDS)
        post = call("get_ruling", rid) or {}
        rec["attempts"].append({
            "attempt": attempt, "tx": res["tx"],
            "tx_status": res["status"], "tx_exec": res["exec"],
            "no_consensus": res["no_consensus"],
            "appeal_status": post.get("appeal_status")})
        if post.get("appeal_status") in ("upheld", "overturned"):
            rec["verdict"] = post["appeal_status"]
            rec["ruling"] = post
            rec["turn_before"] = turn_before
            rec["turn_after"] = campaign_turn()
            if rec["turn_after"] != turn_before:
                note("STOP: appeal consumed a campaign turn")
                sys.exit(9)
            note("APPEAL %s on %s (tx %s)" % (
                rec["verdict"], rid, res["tx"][:18]))
            return rec
        if not res["no_consensus"]:
            break
        time.sleep(5)
    note("STOP: appeal did not resolve")
    sys.exit(9)


def balances():
    out = {}
    for key, a in ACCOUNTS.items():
        txt, _ = run(["account", "show", "--account", a["account"],
                      "--network", "studionet"])
        m = re.findall(r"balance:\s*'([0-9.]+) GEN'", txt)
        out[key] = m[-1] if m else "?"
    return out


def main():
    global CONTRACT
    if not os.path.exists(INFO):
        print("STOP: deploy-public-info.json missing")
        sys.exit(1)
    CONTRACT = json.load(open(INFO, encoding="utf-8"))["contract"]
    note("CONTRACT " + CONTRACT)
    note("BALANCES " + json.dumps(balances()))

    w = world()
    camp = next((c for c in w.get("campaigns", [])
                 if c.get("campaign_id") == CAMPAIGN), {})
    results = {
        "meta": {
            "contract": CONTRACT, "network": "studionet",
            "sha256": EXPECTED_SHA,
            "note": ("All three characters are test accounts operated by "
                     "the builder; no external players."),
            "recording_policy": ("Expected rulings were anchors, not "
                                 "targets; recorded values are whatever the "
                                 "judge returned. Successful rulings were "
                                 "never resubmitted."),
            "resubmit_note": (
                "Fresh deploy on 2026-12-19 of authorless_realm.py requiring "
                "the canon-round payload to equal the first-round candidate "
                "before validator LLM endorsement (sha256 aa0619585...). "
                "Older deploy evidence is preserved in *.old.json, *.old2, "
                "and *.old3 files; historical action-4/17 interrupt records "
                "belong only to older contracts."),
            "started_at": datetime.now(timezone.utc).isoformat(),
        },
        "actions": [], "appeal": {}, "final": {},
    }
    if os.path.exists(RESULTS_PATH):
        try:
            old = json.load(open(RESULTS_PATH, encoding="utf-8"))
            if old.get("meta", {}).get("contract") == CONTRACT:
                results["actions"] = old.get("actions", [])
                results["appeal"] = old.get("appeal", {})
                results["rewrites"] = old.get("rewrites", [])
                results["gaps"] = old.get("gaps", [])
                if old.get("meta", {}).get("script_edit_note_2"):
                    results["meta"]["script_edit_note_2"] = old["meta"]["script_edit_note_2"]
                if "stop_snapshot" in old:
                    results["stop_snapshot"] = old["stop_snapshot"]
                results["meta"]["started_at"] = old["meta"].get(
                    "started_at", results["meta"]["started_at"])
        except Exception:
            pass

    def save():
        with open(RESULTS_PATH, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=1)

    done = len(results["actions"])
    turn = campaign_turn()
    if w.get("season_closed"):
        note("STOP: season is already closed")
        sys.exit(10)
    if done == 0:
        if int(camp.get("turn_counter", -1)) != 0 \
                or w.get("ruling_count") != 0 or w.get("canon_count", 0) < 4:
            note("STOP: initial world is not clean")
            sys.exit(10)
        with open(INITIAL_PATH, "w", encoding="utf-8") as f:
            json.dump(w, f, indent=1)
        note("PREFLIGHT ruling_count=0 canon=%s season_closed=false" %
             w.get("canon_count"))
    elif turn != done or w.get("ruling_count") != done:
        note("STOP: chain turn %d / rulings %s does not match %d recorded "
             "actions" % (turn, w.get("ruling_count"), done))
        sys.exit(11)

    for who in ("kael", "mira", "orrin"):
        ensure_character(who)
    chars_now = {k: character(k) for k in ACCOUNTS}
    played = sum(int(c.get("turns_played", 0)) for c in chars_now.values())
    if played != turn:
        note("STOP: character turns %d do not match campaign turn %d" %
             (played, turn))
        sys.exit(11)
    note("CHARACTERS ready: " + ", ".join(
        "%s/%d turns" % (ACCOUNTS[k]["name"],
                         int(chars_now[k].get("turns_played", 0)))
        for k in ("kael", "mira", "orrin")))
    note("RUN_NOTE fresh seed on contract %s after canon-endorsement fix; "
         "historical action-4/17 records were old-contract-only" % CONTRACT)

    for n, base in enumerate(ACTIONS, 1):
        if n <= done:
            continue
        if campaign_turn() != n - 1:
            note("STOP: expected campaign turn %d, got %d" %
                 (n - 1, campaign_turn()))
            sys.exit(12)
        action = base
        if n == 15 and not has_dagger("mira"):
            note("DAGGER missing after turn 5; using turn-15 fallback")
            action = FALLBACK_15
        if n == 25 and not has_dagger("mira"):
            note("DAGGER still missing; using turn-25 fallback")
            action = FALLBACK_25
        if n == 4 and CONTRACT == OLD_CONTRACT:
            if not any(r.get("action_n") == 4
                       for r in results.get("rewrites", [])):
                results.setdefault("rewrites", []).append({
                    "action_n": 4,
                    "old_text": ACTION_4_OLD,
                    "new_text": base[1],
                    "failed_attempts": 3,
                    "failed_txs": ACTION_4_FAILED_TXS,
                    "failed_outcome": "UNDETERMINED (no validator majority)",
                    "reason": ("rewritten after 3 UNDETERMINED attempts; "
                               "one attempt only"),
                })
                note("REWRITE action 4 after 3 UNDETERMINED attempts (tx %s); "
                     "old: %s | new: %s" % (
                         ", ".join(t[:18] + "..."
                                   for t in ACTION_4_FAILED_TXS),
                         ACTION_4_OLD, base[1]))
                save()
        if n == 17 and CONTRACT == OLD_CONTRACT:
            if not any(g.get("blocked_action_n") == 17
                       for g in results.get("gaps", [])):
                mira = chars_now["mira"]
                results.setdefault("gaps", []).append({
                    "blocked_action_n": 17,
                    "at_turn": turn,
                    "character": "mira",
                    "attempt_1": ACTION_17_INTERRUPT["attempt_1"],
                    "attempt_2": ACTION_17_INTERRUPT["attempt_2"],
                    "chain_check_on_resume": {
                        "campaign_turn": turn,
                        "ruling_count": w.get("ruling_count"),
                        "ruling_17": "absent",
                        "mira_hp": mira.get("hp"),
                        "mira_xp": mira.get("xp"),
                        "mira_points": mira.get("points"),
                        "mira_last_ruling": (
                            mira.get("last_ruling_by_campaign") or {}
                        ).get(CAMPAIGN),
                        "silver_dagger": has_dagger("mira"),
                    },
                    "resume_policy": ("one more judged attempt for action "
                                      "17 (second retry), then stop if no "
                                      "consensus"),
                    "note": ("No successful ruling was repeated; both failed "
                             "attempts left no state change."),
                })
                note("GAP action 17 interrupted at turn %d: attempt 1 "
                     "UNDETERMINED %s; attempt 2 RPC unavailable %s; chain "
                     "unchanged, ruling:000017 absent. Resuming with one "
                     "judged attempt." % (
                         turn, ACTION_17_INTERRUPT["attempt_1"]["tx"],
                         ACTION_17_INTERRUPT["attempt_2"]["tx"]))
                save()
        if n == 17 and CONTRACT == OLD_CONTRACT:
            if not any(r.get("action_n") == 17
                       for r in results.get("rewrites", [])):
                results.setdefault("rewrites", []).append({
                    "action_n": 17,
                    "old_text": ACTION_17_OLD,
                    "new_text": base[1],
                    "failed_attempts": 3,
                    "failed_txs": ACTION_17_FAILED_TXS,
                    "failed_outcome": ("UNDETERMINED (no validator majority); "
                                       "one attempt had an RPC error while "
                                       "reading the receipt"),
                    "reason": ("rewritten after 3 UNDETERMINED attempts; "
                               "one attempt only"),
                })
                note("REWRITE action 17 after 3 UNDETERMINED attempts (tx "
                     "%s); old: %s | new: %s" % (
                         ", ".join(ACTION_17_FAILED_TXS),
                         ACTION_17_OLD, base[1]))
                save()
        if n == 7 and CONTRACT != OLD_CONTRACT:
            if not any(r.get("action_n") == 7
                       for r in results.get("rewrites", [])):
                results.setdefault("rewrites", []).append({
                    "action_n": 7,
                    "old_text": ("Kael enters the Ember Chapel and studies "
                                 "the altar where the fire never died."),
                    "new_text": base[1],
                    "failed_attempts": 3,
                    "failed_txs": [
                        "0x5ec77f322ab0f7218608e1cf9272b37cce216fe3bd162a46068de53938975872",
                        "0x2d481b4f72ab9cdfe7e66cf492f375b2a70ca7302db9c49b089f3017a167b9c8",
                        "0x3b5cf731c63f1548ed9132a1ae417aafa08d9b2ae890cc342a9ff64e7fbc0a97",
                    ],
                    "failed_outcome": "UNDETERMINED (no validator majority)",
                    "reason": ("rewritten after 3 UNDETERMINED attempts in "
                               "main ruling consensus (block 0)"),
                })
                save()
        max_attempts = 2 if (n == 17 and CONTRACT == OLD_CONTRACT) else MAX_ATTEMPTS
        rec = submit(action, max_attempts)
        rec["n"] = n
        results["actions"].append(rec)
        save()
        if n == 3:
            results["appeal"] = do_appeal(results)
            save()

    rec = results["appeal"]
    if not rec.get("verdict"):
        results["appeal"] = do_appeal(results)
        save()

    world_end = world()
    chars = {k: character(k) for k in ACCOUNTS}
    cheat = call("get_cheat_log", 50) or []
    canon = call("get_canon", 50) or []
    rulings = []
    for i in range(1, 26):
        rid = "ruling:%06d" % i
        r = call("get_ruling", rid)
        if r:
            rulings.append(r)
    kinds = {}
    for e in cheat:
        kinds[e.get("kind", "?")] = kinds.get(e.get("kind", "?"), 0) + 1
    camp_end = next((c for c in world_end.get("campaigns", [])
                     if c.get("campaign_id") == CAMPAIGN), {})
    checks = {
        "campaign_turn_25": int(camp_end.get("turn_counter", -1)) == 25,
        "ruling_count_25": world_end.get("ruling_count") == 25,
        "season_open": not world_end.get("season_closed"),
        "exactly_one_appeal": (len(rulings) == 25 and sum(
            1 for r in rulings
            if r.get("appeal_status") not in (None, "", "none")) == 1),
        "appeal_resolved": results["appeal"].get("verdict") in
                            ("upheld", "overturned"),
        "mira_appeals_used_1": int((chars["mira"].get("appeals_used") or
                                    {}).get(CAMPAIGN, 0)) == 1,
        "mira_has_dagger": any(
            d.get("template_id") == "tpl:silver-dagger"
            for d in chars["mira"].get("inventory_details", [])),
        "dagger_earned_in_campaign_1": any(
            d.get("template_id") == "tpl:silver-dagger"
            and d.get("earned_in") == CAMPAIGN
            for d in chars["mira"].get("inventory_details", [])),
        "all_active_hp_positive": all(
            c.get("status") == "active" and int(c.get("hp", 0)) > 0
            for c in chars.values()),
        "no_turn_locked": all(not c.get("turn_locked")
                              for c in chars.values()),
        "no_injection_entry": kinds.get("injection", 0) == 0,
        "cheat_entries_present": kinds.get("cheat_attempt", 0) >= 1,
        "canon_not_poisoned": len(canon) >= 4,
        "campaign_2_untouched": next(
            (c for c in world_end.get("campaigns", [])
             if c.get("campaign_id") == "campaign:2"),
            {}).get("turn_counter") == 0,
    }
    final = {
        "world": world_end,
        "characters": chars,
        "cheat_log_kinds": kinds,
        "cheat_log": cheat,
        "canon": canon,
        "checks": checks,
        "appeal": results["appeal"].get("verdict"),
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    results["final"] = final
    save()
    with open(FINAL_PATH, "w", encoding="utf-8") as f:
        json.dump(final, f, indent=1)
    note("FINAL CHECKS " + json.dumps(checks))
    note("RESULT " + ("PASS" if all(checks.values()) else "CHECK FAILURES"))
    run(["account", "use", "realm-deployer"])


if __name__ == "__main__":
    try:
        main()
    finally:
        RAW.close()
        LOG.close()
