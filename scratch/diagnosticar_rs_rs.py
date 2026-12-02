import sys, os
sys.path.insert(0, os.path.abspath('.'))

import web_app
from fastapi.testclient import TestClient
import re

client = TestClient(web_app.app)
resp = client.get("/")
print("Status:", resp.status_code)
html = resp.text

rs_rs = re.findall(r'R\$\s*R\$[^<"]*', html)
print(f"Total ocorrências de 'R$ R$' no HTML renderizado: {len(rs_rs)}")
for occ in rs_rs:
    print("  ->", occ[:80])

# Also check for any 'R$' that precedes a filter or span
print("\n--- Buscando no index.html e outros templates por 'R$ {{' ou 'R$&nbsp;{{' ---")
with open("templates/index.html", "r", encoding="utf-8") as f:
    idx_content = f.read()

double_symbol = re.findall(r'R\$\s*(?:&nbsp;)?\s*\{\{[^}]*moeda[^}]*\}\}', idx_content)
print(f"Total 'R$ {{...|moeda}}' no index.html: {len(double_symbol)}")
for ds in double_symbol:
    print("  ->", ds)

# Also check base.html or other templates
with open("templates/base.html", "r", encoding="utf-8") as f:
    base_content = f.read()
double_base = re.findall(r'R\$\s*(?:&nbsp;)?\s*\{\{[^}]*moeda[^}]*\}\}', base_content)
print(f"Total 'R$ {{...|moeda}}' no base.html: {len(double_base)}")
for ds in double_base:
    print("  ->", ds)

# Check formatar_moeda_br implementation
with open("web_app.py", "r", encoding="utf-8") as f:
    code = f.read()

m = re.search(r'def formatar_moeda_br\(.*?\n(?=def |\Z)', code, re.DOTALL)
if m:
    print("\n--- formatar_moeda_br ---")
    print(m.group(0))
