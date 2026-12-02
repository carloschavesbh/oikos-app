import urllib.request
import re

url = "http://127.0.0.1:8000/lancamentos?mes=8&ano=2026"
with urllib.request.urlopen(url) as response:
    html = response.read().decode('utf-8')

# Pegar a primeira linha de transação normal ou atrasada
m = re.search(r'(<!-- Ações Compactas -->.*?</td>)', html, re.DOTALL)
if m:
    print("--- BLOCO DE AÇÕES COMPACTAS ENCONTRADO NO HTML ---")
    print(m.group(1))
else:
    print("Bloco não encontrado!")

