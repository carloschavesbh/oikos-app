import sys
sys.path.insert(0, ".")
import urllib.request
import json
import sqlite3
from web_app import obter_caminho_banco
import saldo_service

conn = sqlite3.connect(obter_caminho_banco())
saldo_antes = float(saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"])
conn.close()

# 1. Faz a requisição POST para /api/baixa/2629
req_data = {
    "juros": 2.50,
    "desconto": 0.0,
    "conta_id": 1,
    "data_pagamento": "2026-11-04"
}

req = urllib.request.Request(
    "http://127.0.0.1:8000/api/baixa/2629",
    data=json.dumps(req_data).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req, timeout=5) as resp:
    res = json.loads(resp.read().decode("utf-8"))
    print("Resposta POST /api/baixa/2629:", res)

conn = sqlite3.connect(obter_caminho_banco())
saldo_depois = float(saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"])
cur = conn.cursor()
cur.execute("SELECT id, descricao, valor, pago, status_pagamento, valor_pago, juros, desconto FROM transacoes WHERE id = 2629")
row_trans = cur.fetchone()
print("Transação 2629 no DB após baixa:", row_trans)
conn.close()

print(f"Saldo Mercado Pago: Antes R$ {saldo_antes:.2f} -> Depois R$ {saldo_depois:.2f} (Diferença: R$ {saldo_antes - saldo_depois:.2f})")
assert round(saldo_antes - saldo_depois, 2) == 29.04, f"Diferença deveria ser 29.04, foi {saldo_antes - saldo_depois:.2f}"
assert row_trans[3] == 1, "pago deveria ser 1"
assert row_trans[5] == 29.04, f"valor_pago deveria ser 29.04, foi {row_trans[5]}"
assert row_trans[6] == 2.50, f"juros deveria ser 2.50, foi {row_trans[6]}"

# 2. Faz a reversão via POST /api/pagamento/desfazer/2629
req_desfazer = urllib.request.Request(
    "http://127.0.0.1:8000/api/pagamento/desfazer/2629",
    data=json.dumps({"motivo": "Reversão teste"}).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(req_desfazer, timeout=5) as resp_d:
    res_d = json.loads(resp_d.read().decode("utf-8"))
    print("\nResposta POST /api/pagamento/desfazer/2629:", res_d)

conn = sqlite3.connect(obter_caminho_banco())
saldo_revertido = float(saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"])
cur = conn.cursor()
cur.execute("SELECT id, descricao, valor, pago, status_pagamento, valor_pago, juros, desconto FROM transacoes WHERE id = 2629")
row_revertido = cur.fetchone()
print("Transação 2629 no DB após desfazer:", row_revertido)
conn.close()

print(f"Saldo Mercado Pago Revertido: R$ {saldo_revertido:.2f} (Esperado: R$ {saldo_antes:.2f})")
assert round(saldo_revertido, 2) == round(saldo_antes, 2), "Saldo não restaurado ao valor inicial exato!"
assert row_revertido[3] == 0, "pago deveria ser 0"
assert row_revertido[5] is None, "valor_pago deveria ser None"

print("\n[VALIDAÇÃO COMPLETA DE ENDPOINTS HTTP APROVADA COM SUCESSO!]")

