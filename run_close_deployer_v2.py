#!/usr/bin/env python3
"""close_season from the deployer account on the v2 contract.

Expected revert: 'Season cannot close yet' (campaign 1 has 18 of 40 rulings).
If the deployer-only error appears instead, stop. Evidence:
day2-v2-close-deployer-raw.txt + day2-v2-close-deployer-receipt.txt.
Usage: python run_close_deployer_v2.py <contract>
"""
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
PW = open(os.path.join(TMP, "opencode", "realm-deployer.pw"),
          encoding="utf-8").read()
CONTRACT = sys.argv[1] if len(sys.argv) > 1 else ""
RAW = os.path.join(BASE, "day2-v2-close-deployer-raw.txt")
RECEIPT = os.path.join(BASE, "day2-v2-close-deployer-receipt.txt")
WANT = "Season cannot close yet"
STOP = "Only the deployer can close the season"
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


if not CONTRACT:
    print("usage: python run_close_deployer_v2.py <contract>")
    sys.exit(2)

switch = run(["account", "use", "realm-deployer"])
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

receipt = ""
if tx:
    receipt = run(["receipt", tx[0], "--wait-until", "decided", "--raw"],
                  password=PW)
    with open(RECEIPT, "w", encoding="utf-8") as f:
        f.write(receipt + "\n")

with open(RAW, "w", encoding="utf-8") as f:
    f.write("$ genlayer account use realm-deployer\n" + switch + "\n")
    f.write("$ genlayer write " + CONTRACT + " close_season\n"
            + first + "\n")
    if retry:
        f.write("$ genlayer write " + CONTRACT + " close_season"
                " --gas-limit 500000 --fees <estimate>\n" + retry + "\n")

status = re.findall(r"statusName:\s*'(\w+)'", retry or first)
execres = re.findall(r"txExecutionResultName:\s*'(\w+)'", retry or first)
result_names = re.findall(r"result_name:\s*'(\w+)'", receipt)
payloads = re.findall(r"payload:\s*'([^']*)'", receipt)
found_stop = STOP in first + retry + receipt
found_want = WANT in first + retry + receipt
print("TX", tx[0] if tx else "(none)")
print("STATUS", status[-1] if status else "(none)")
print("EXEC", execres[-1] if execres else "(none)")
print("RESULT_NAME", result_names[-1] if result_names else "(none)")
print("PAYLOADS", payloads[-3:])
print("EXPECTED_ERROR_PRESENT", found_want and not found_stop)
if found_stop:
    print("STOP: deployer-only error appeared")
sys.exit(0 if (found_want and not found_stop and tx) else 1)
