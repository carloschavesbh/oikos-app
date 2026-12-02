import urllib.request
import re

url = "http://127.0.0.1:8000/lancamentos?mes=8&ano=2026"
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as response:
    html = response.read().decode('utf-8')

matches = [m.start() for m in re.finditer(r'WellHub J', html)]
print(f"Encontrados {len(matches)} matches para 'WellHub J' no HTML de Agosto/2026")

for idx, pos in enumerate(matches):
    trecho = html[max(0, pos-400):min(len(html), pos+600)]
    print(f"--- MATCH {idx+1} ---")
    print(trecho)
    print("--------------------")

