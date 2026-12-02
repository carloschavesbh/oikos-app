import urllib.request
import re

url = 'http://127.0.0.1:8000/lancamentos?mes=8&ano=2026'
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8')

matches = re.findall(r'<td class="[^"]*min-w-\[120px\][^"]*">.*?</td>', html, re.DOTALL)
print(f"Total de tds de ações encontradas: {len(matches)}")
if matches:
    print("--- EXEMPLO DE TD DE AÇÕES ---")
    print(matches[0])

