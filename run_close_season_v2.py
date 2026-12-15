#!/usr/bin/env python3
"""Call close_season from the non-deployer test account (v2 deploy).

Must fail with 'Only the deployer can close the season'. The call reverts, so
the default fee estimation aborts before submission; retry with the fee object
from that failed estimate (plus gas limit) so a real tx is sent and its raw
receipt captured. Output: close-season-v2-raw.txt.
Usage: python run_close_season_v2.py <contract>
"""
import base64
import json
import os
import re
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("TEMP", BASE)
NODE = shutil.which("node") or "node"
CLI = os.path.join(TMP, "opencode", "glcli", "node_modules", "genlayer",
                   "dist", "index.js")
PW = open(os.path.join(TMP, "opencode", "realm-other.pw"),
          encoding="utf-8").read()
CONTRACT = sys.argv[1] if len(sys.argv) > 1 else ""
RAW = os.path.join(BASE, "close-season-v2-raw.txt")
EXPECTED = "Only the deployer can close the season"
FEES = {
    "distribution": {
        "leaderTimeunitsAllocation": "100",
        "validatorTimeunitsAllocation": "200",
        "appealRounds": "0",
        "executionBudgetPerRound": "25000000000000000",
        "executionConsumed": "0",
        "totalMessageFees": "0",
        "rotations": ["3"],
        "maxPriceGenPerTimeUnit": "2",
        "storageFeeMaxGasPrice": "300000000",
        "receiptFeeMaxGasPrice": "300000000",
    },
    "messageAllocations": [],
    "feeValue": "100000000000010352",
}


def clean(s):
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)


def run(args, password=None):
    p = subprocess.run([NODE, CLI] + args,
                       input=(password + "\n") if password else None,
                       capture_output=True, text=True, timeout=600,
                       encoding="utf-8", errors="replace")
    return clean(p.stdout + p.stderr)


def has_expected(out):
    if EXPECTED in out:
        return True
    for blob in re.findall(r"result:\s*'([A-Za-z0-9+/=]+)'", out):
        try:
            if EXPECTED in base64.b64decode(blob).decode("utf-8", "replace"):
                return True
        except Exception:
            pass
    return False


if not CONTRACT:
    print("usage: python run_close_season_v2.py <contract>")
    sys.exit(2)

switch = run(["account", "use", "realm-other"])
first = run(["write", CONTRACT, "close_season"], password=PW)
retry = ""
tx = re.findall(r"(?:Write Transaction Hash|Transaction Hash):\s*"
                r"(0x[0-9a-fA-F]{64})", first)
if not tx:
    retry = run(["write", CONTRACT, "close_season",
                 "--gas-limit", "500000", "--fees", json.dumps(FEES)],
                password=PW)
    tx = re.findall(r"(?:Write Transaction Hash|Transaction Hash):\s*"
                    r"(0x[0-9a-fA-F]{64})", retry)
switch_back = run(["account", "use", "realm-deployer"])

receipt = ""
if tx:
    receipt = run(["receipt", tx[0], "--stderr"])

with open(RAW, "w", encoding="utf-8") as f:
    f.write("$ genlayer account use realm-other\n" + switch + "\n")
    f.write("$ genlayer write " + CONTRACT + " close_season\n"
            + first + "\n")
    if retry:
        f.write("$ genlayer write " + CONTRACT + " close_season"
                " --gas-limit 500000 --fees <estimate>\n" + retry + "\n")
    if receipt:
        f.write("$ genlayer receipt " + (tx[0] if tx else "")
                + " --stderr\n" + receipt + "\n")
    f.write("$ genlayer account use realm-deployer\n" + switch_back + "\n")

status = re.findall(r"statusName:\s*'(\w+)'", retry or first)
execres = re.findall(r"txExecutionResultName:\s*'(\w+)'", retry or first)
found = has_expected(first + retry + receipt)
print("TX", tx[0] if tx else "(none)")
print("STATUS", status[-1] if status else "(none)")
print("EXEC", execres[-1] if execres else "(none)")
print("EXPECTED_ERROR_PRESENT", found)
print("TAIL")
print((retry or first)[-1500:])
if receipt:
    print("RECEIPT_TAIL")
    print(receipt[-1200:])
sys.exit(0 if found and tx else 1)
