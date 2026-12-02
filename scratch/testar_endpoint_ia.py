# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from web_app import app
import datetime

client = TestClient(app)

print("=== TESTANDO ENDPOINT /api/ia/interpretar-transacao ===")

# Teste 1: "Paguei 89 de luz hoje"
res1 = client.post("/api/ia/interpretar-transacao", json={"texto": "Paguei 89 de luz hoje no Mercado Pago"})
print("Status Teste 1:", res1.status_code)
d1 = res1.json()
print("Resposta 1:", d1)
assert res1.status_code == 200
assert d1["sucesso"] is True
assert d1["dados"]["tipo"] == "despesa"
assert d1["dados"]["valor"] == 89.0
assert d1["dados"]["data"] == datetime.date.today().isoformat()
print("[OK] Teste 1 APROVADO!")

# Teste 2: "Recebi 150 de corrida 99 ontem"
res2 = client.post("/api/ia/interpretar-transacao", json={"texto": "Recebi 150 de corrida 99 ontem"})
print("Status Teste 2:", res2.status_code)
d2 = res2.json()
print("Resposta 2:", d2)
ontem = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
assert res2.status_code == 200
assert d2["sucesso"] is True
assert d2["dados"]["tipo"] == "receita"
assert d2["dados"]["valor"] == 150.0
assert d2["dados"]["data"] == ontem
print("[OK] Teste 2 APROVADO!")

print("=== TODOS OS TESTES DO BACKEND PASSARAM COM SUCESSO! ===")

