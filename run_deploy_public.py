#!/usr/bin/env python3
"""Fresh public-demo deploy of the frozen authorless_realm.py.

Password comes from ~/.genlayer/passwords and is piped to stdin, never
printed. New evidence files only: deploy-public-raw.txt,
deploy-public-info.json, deploy-public-initial-world.json.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("TEMP", BASE)
NODE = shutil.which("node") or "node"
CLI = os.path.join(TMP, "opencode", "glcli", "node_modules", "genlayer",
                   "dist", "index.js")
PW = open(os.path.join(os.environ["USERPROFILE"], ".genlayer", "passwords",
                       "realm-deployer.pw"), encoding="utf-8").read().strip()
RAW = os.path.join(BASE, "deploy-public-raw.txt")
INFO = os.path.join(BASE, "deploy-public-info.json")
INITIAL = os.path.join(BASE, "deploy-public-initial-world.json")
CONTRACT_FILE = os.path.join(BASE, "authorless_realm.py")
EXPECTED_SHA = "b5ea47f288de4f1428097f0a483b8c3d99ea68f19ee2fb6f65d78ccfdb156f56"


def clean(s):
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)


def run(args, password=None):
    p = subprocess.run([NODE, CLI] + args,
                       input=(password + "\n") if password else None,
                       capture_output=True, text=True, timeout=1800,
                       encoding="utf-8", errors="replace")
    return clean(p.stdout + p.stderr), p.returncode


def call(method):
    out, rc = run(["call", CONTRACT, method])
    i = out.find("Result:")
    s = out[i + 7:].lstrip() if i >= 0 else out.lstrip()
    try:
        return json.JSONDecoder().raw_decode(s[s.find("{"):])[0]
    except Exception:
        return None


if os.path.exists(INFO) or os.path.exists(RAW):
    print("STOP: deploy-public evidence already exists")
    sys.exit(1)

sha = hashlib.sha256(open(CONTRACT_FILE, "rb").read()).hexdigest()
if sha != EXPECTED_SHA:
    print("STOP: sha256 mismatch", sha)
    sys.exit(1)

use_out, _ = run(["account", "use", "realm-deployer"])
out, rc = run(["deploy", "--contract", CONTRACT_FILE], password=PW)
with open(RAW, "w", encoding="utf-8") as f:
    f.write("$ genlayer account use realm-deployer\n" + use_out + "\n")
    f.write("$ genlayer deploy --contract authorless_realm.py\n"
            + out + "\n")

tx = re.findall(r"(?:Deployment Transaction Hash|'Transaction Hash')\s*:\s*"
                r"['\"]?(0x[0-9a-fA-F]{64})", out)
addr = re.findall(r"'Contract Address':\s*'(0x[0-9a-fA-F]{40})'", out)
consensus = re.findall(r"Consensus Status:\s*\n?(\w+)", out)
ok = (rc == 0 and "Contract deployed successfully" in out
      and tx and addr and consensus and consensus[-1] == "ACCEPTED")
print("DEPLOY_OK", bool(ok))
print("CONTRACT", addr[-1] if addr else "(none)")
print("DEPLOY_TX", tx[-1] if tx else "(none)")
print("CONSENSUS", consensus[-1] if consensus else "(none)")
print("FILE_SHA256", sha)
if not ok:
    print("STOP: deploy did not reach ACCEPTED")
    sys.exit(1)

CONTRACT = addr[-1]
world = call("get_world")
with open(INITIAL, "w", encoding="utf-8") as f:
    json.dump(world, f, indent=1)
info = {
    "contract": CONTRACT,
    "deploy_tx": tx[-1],
    "sha256": sha,
    "network": "studionet",
    "deployer": "0x4aeac2c3205c3fefe9d41e5ff5fed3cd02759a5c",
    "deployed_at": datetime.now(timezone.utc).isoformat(),
    "accounts_note": ("All three characters are test accounts operated by the "
                      "builder; no external players."),
}
with open(INFO, "w", encoding="utf-8") as f:
    json.dump(info, f, indent=1)
print("INITIAL_RULINGS", (world or {}).get("ruling_count"))
print("INITIAL_CANON", (world or {}).get("canon_count"))
print("INITIAL_SEASON_CLOSED", (world or {}).get("season_closed"))
