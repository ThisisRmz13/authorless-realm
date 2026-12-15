#!/usr/bin/env python3
"""Fresh deploy of authorless_realm.py to Studionet (v2 evidence).

Password is read from a temp file and piped to CLI stdin, never printed.
Raw CLI output goes to deploy-v2-raw.txt.
"""
import hashlib
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("TEMP", BASE)
CLI = os.path.join(TMP, "opencode", "glcli", "node_modules", ".bin",
                   "genlayer.cmd")
PW = open(os.path.join(TMP, "opencode", "realm-deployer.pw"),
          encoding="utf-8").read()
RAW = os.path.join(BASE, "deploy-v2-raw.txt")


def clean(s):
    return re.sub(r"\x1b\[[0-9;]*[A-Za-z]", "", s)


p = subprocess.run(["cmd.exe", "/c", CLI, "deploy",
                    "--contract", "authorless_realm.py"],
                   input=PW + "\n", capture_output=True, text=True,
                   timeout=1800,
                   encoding="utf-8", errors="replace")
out = clean(p.stdout + p.stderr)
with open(RAW, "w", encoding="utf-8") as f:
    f.write("$ genlayer deploy --contract authorless_realm.py\n" + out + "\n")
print(out)
sha = hashlib.sha256(open(os.path.join(BASE, "authorless_realm.py"),
                          "rb").read()).hexdigest()
print("FILE_SHA256", sha)
print("EXIT", p.returncode)
sys.exit(p.returncode)
