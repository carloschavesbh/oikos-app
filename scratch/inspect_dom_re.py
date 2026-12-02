import urllib.request
import re

url = 'http://127.0.0.1:8000/lancamentos?mes=8&ano=2026'
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8')

# Pegar as primeiras 3 ocorrências de <td ...> com botões de ação
matches = re.findall(r'<td class="[^"]*whitespace-nowrap[^"]*">.*?</td>', html, re.DOTALL)
print(f"Total de tds com whitespace-nowrap encontradas: {len(matches)}")
for i, m in enumerate(matches[:3]):
    print(f"\n--- TD {i+1} ---")
    print(m)

