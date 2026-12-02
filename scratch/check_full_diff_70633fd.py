# -*- coding: utf-8 -*-
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

res = subprocess.run("git diff 70633fd", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
print("--- DIFERENÇA COMPLETA DO WORKING TREE ATUAL EM RELAÇÃO A 70633fd ---")
lines = res.stdout.splitlines()
files_changed = set()
for l in lines:
    if l.startswith("diff --git"):
        files_changed.add(l)
        print(l)

print(f"\nTotal de arquivos com diferença em relação a 70633fd: {len(files_changed)}")

