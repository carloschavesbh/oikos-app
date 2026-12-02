import sys
import os

sys.path.insert(0, os.path.abspath("."))
sys.stdout.reconfigure(encoding='utf-8')

import sqlite3
from fastapi.testclient import TestClient
from web_app import app

client = TestClient(app)

response = client.get("/cartoes?c=40&mes=11&ano=2026")
assert response.status_code == 200, f"Status code esperado 200, obtido {response.status_code}"
html = response.text

print("Página /cartoes carregada com status 200!")

# Verificar no HTML:
# 1. Total da fatura
assert "1.935,12" in html, "Total da fatura R$ 1.935,12 não encontrado no HTML"
print("✓ Total da fatura R$ 1.935,12 encontrado!")

# 2. Limite total
assert "2.500,00" in html, "Limite total R$ 2.500,00 não encontrado no HTML"
print("✓ Limite total R$ 2.500,00 encontrado!")

# 3. Limite disponível
assert "564,88" in html, "Limite disponível R$ 564,88 não encontrado no HTML"
print("✓ Limite disponível R$ 564,88 encontrado!")

# 4. Percentual de uso 77.4%
assert "77.4%" in html or "77,4%" in html, "Percentual de uso 77.4% não encontrado no HTML"
print("✓ Percentual de uso 77.4% encontrado!")

# 5. Conferir itens da fatura
itens_esperados = [
    ("Lava e Seca", "333,00", "5/6", "Família"),
    ("Presente NUPOTE", "68,68", "3/3", "Família"),
    ("Empréstimo pagamento de contas", "211,30", "À vista", "Carlos"),
    ("Internet Banda Larga", "127,70", "À vista", "Família"),
    ("Empréstimo Cartão Juros", "81,27", "À vista", "Carlos"),
    ("Empréstimo Cartão", "570,00", "À vista", "Carlos"),
    ("Venvanse", "231,17", "À vista", "Carlos"),
    ("Juros Empréstimo cartão", "32,00", "À vista", "Carlos"),
    ("Empréstimo cartão Crédito", "280,00", "À vista", "Carlos"),
]

for desc, val, parc, resp in itens_esperados:
    assert desc in html, f"Descrição '{desc}' não encontrada no HTML"
    assert val in html, f"Valor '{val}' não encontrado no HTML"
    assert parc in html, f"Parcela '{parc}' não encontrada no HTML"
    assert resp in html, f"Responsável '{resp}' não encontrado no HTML"
    print(f"✓ Item confirmado: {desc} | R$ {val} | {parc} | {resp}")

print("\nTodos os 9 lançamentos reais e métricas foram validados com 100% de sucesso!")
