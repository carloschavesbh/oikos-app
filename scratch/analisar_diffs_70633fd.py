# -*- coding: utf-8 -*-
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def run(cmd):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return res.stdout.strip()

for f in ["templates/base.html", "templates/index.html", "web_app.py"]:
    print(f"==================================================")
    print(f"DIFF DE {f} ENTRE 70633fd E HEAD:")
    print(f"==================================================")
    diff_text = run(f"git diff 70633fd HEAD -- {f}")
    lines = diff_text.splitlines()
    print(f"Total de linhas no diff: {len(lines)}")
    # Exibir resumo das primeiras linhas e estatística
    stat = run(f"git diff --stat 70633fd HEAD -- {f}")
    print(f"Stat: {stat}")
    print()

