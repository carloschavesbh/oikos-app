# -*- coding: utf-8 -*-
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def run(cmd):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return res.stdout.strip()

print("--- COMMITS ENTRE 70633fd e HEAD ---")
print(run("git log --stat 70633fd..HEAD"))

print("\n--- ARQUIVOS ALTERADOS NO TOTAL (70633fd..HEAD) ---")
print(run("git diff --name-status 70633fd HEAD"))

print("\n--- REFLOG RECENTE ---")
print(run("git reflog -n 10"))

