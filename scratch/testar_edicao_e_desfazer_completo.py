import sys
import os
sys.path.insert(0, os.path.abspath("."))
import sqlite3
import json
import urllib.request
import saldo_service

sys.stdout.reconfigure(encoding='utf-8')

print("=== INICIANDO BATERIA DE TESTES DE EDIÇÃO E DESFAZER BAIXA ===")

# 1. Testar edição de Despesa (ID 71 - Claro Móvel Carlos)
print("\n--- 1. TESTE DE EDIÇÃO DE DESPESA ---")
url_editar = "http://127.0.0.1:8000/api/lancamentos/editar"

payload_despesa = {
    "id": "71",
    "data": "2026-11-19",
    "tipo": "despesa",
    "valor": "33.97",
    "descricao": "Claro Móvel Carlos (Validado Teste)",
    "categoria": "HABITAÇÃO",
    "subcategoria": "Telefonia / Celular",
    "conta": "Mercado Pago",
    "pago": "0",
    "juros": "0.0",
    "desconto": "0.0",
    "motivo_ajuste": "",
    "escopo_edicao": "somente_esta"
}

# Codificar como multipart/form-data ou x-www-form-urlencoded
data_bytes = urllib.parse.urlencode(payload_despesa).encode('utf-8')
req = urllib.request.Request(url_editar, data=data_bytes, headers={'Content-Type': 'application/x-www-form-urlencoded'})
res = urllib.request.urlopen(req)
resp_json = json.loads(res.read().decode('utf-8'))
print("Resposta edição despesa:", resp_json)
assert resp_json.get("sucesso") is True or resp_json.get("status") == "sucesso"

# Restaurar nome original
payload_despesa["descricao"] = "Claro Móvel Carlos"
data_bytes = urllib.parse.urlencode(payload_despesa).encode('utf-8')
req = urllib.request.Request(url_editar, data=data_bytes, headers={'Content-Type': 'application/x-www-form-urlencoded'})
urllib.request.urlopen(req)
print("[OK] Edição de despesa testada e restaurada com sucesso!")

# 2. Testar edição de Receita (ID 2673 - Empréstimo Cartão)
print("\n--- 2. TESTE DE EDIÇÃO DE RECEITA ---")
payload_receita = {
    "id": "2673",
    "data": "2026-11-02",
    "tipo": "receita",
    "valor": "176.00",
    "descricao": "Empréstimo Cartão",
    "categoria": "Salário",
    "subcategoria": "Renda Extra",
    "conta": "Mercado Pago",
    "pago": "1",
    "juros": "26.00",
    "desconto": "0.00",
    "motivo_ajuste": "Renda validada",
    "escopo_edicao": "somente_esta"
}
data_bytes = urllib.parse.urlencode(payload_receita).encode('utf-8')
req = urllib.request.Request(url_editar, data=data_bytes, headers={'Content-Type': 'application/x-www-form-urlencoded'})
res = urllib.request.urlopen(req)
resp_json = json.loads(res.read().decode('utf-8'))
print("Resposta edição receita:", resp_json)
assert resp_json.get("sucesso") is True or resp_json.get("status") == "sucesso"
print("[OK] Edição de receita testada com sucesso!")

# 3. Testar a Ação "Desfazer" no Empréstimo Cartão (+R$ 176,00 - ID 2673)
print("\n--- 3. TESTE DE DESFAZER RECEBIMENTO (ID 2673) ---")
conn = sqlite3.connect('financas_remodelacao.db')
saldo_antes = saldo_service.calcular_saldo_conta(conn, 1)['saldo_atual']
cur = conn.cursor()
cur.execute("SELECT id, descricao, valor, pago, status_pagamento FROM transacoes WHERE id = 2673")
t_antes = cur.fetchone()
conn.close()

print(f"Estado antes: Saldo Mercado Pago = R$ {saldo_antes}, Transação 2673: {t_antes}")
assert t_antes[3] == 1, "Transação 2673 deve estar paga inicialmente"

url_desfazer = "http://127.0.0.1:8000/api/pagamento/desfazer/2673"
req = urllib.request.Request(url_desfazer, data=b"{}", headers={'Content-Type': 'application/json'})
res = urllib.request.urlopen(req)
resp_desfazer = json.loads(res.read().decode('utf-8'))
print("Resposta desfazer:", resp_desfazer)
assert resp_desfazer.get("sucesso") is True

# Verificar estado pós-reversão no banco
conn = sqlite3.connect('financas_remodelacao.db')
saldo_depois = saldo_service.calcular_saldo_conta(conn, 1)['saldo_atual']
cur = conn.cursor()
cur.execute("SELECT id, descricao, valor, pago, status_pagamento FROM transacoes WHERE id = 2673")
t_depois = cur.fetchone()
conn.close()

print(f"Estado após desfazer: Saldo Mercado Pago = R$ {saldo_depois}, Transação 2673: {t_depois}")

# Validações estritas dos requisitos:
# a) Status da transação de 'pago' para 'pendente' (pago = 0)
assert t_depois[3] == 0, "Transação deve estar com pago = 0"
assert t_depois[4] == 'pendente', "Status de pagamento deve ser 'pendente'"

# b) Registro JAMAIS deletado
assert t_depois[0] == 2673, "O registro deve continuar existindo na tabela!"

# c) Saldo estornado (deduzido no caso de receita revertida)
diferenca = float(saldo_antes - saldo_depois)
print(f"Diferença no saldo: R$ {diferenca:.2f} (Esperado: R$ 176.00)")
assert abs(diferenca - 176.0) < 0.01, f"Saldo deveria ter reduzido em 176.00, mas reduziu em {diferenca}"
print("[OK] Reversão de receita estornou exatamente R$ 176,00 do saldo e colocou o registro como pendente sem deletar!")

# 4. Restaurar o pagamento de 2673 para manter os dados consistentes
print("\n--- 4. RESTAURANDO ESTADO ORIGINAL DA TRANSAÇÃO 2673 ---")
conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()
cur.execute("UPDATE transacoes SET pago = 1, status_pagamento = 'pago', valor_pago = NULL, juros = 26.0 WHERE id = 2673")
conn.commit()
saldo_restaurado = saldo_service.calcular_saldo_conta(conn, 1)['saldo_atual']
conn.close()
print(f"Saldo restaurado de Mercado Pago: R$ {saldo_restaurado} (Esperado: R$ {saldo_antes})")
assert saldo_restaurado == saldo_antes, "Saldo restaurado deve ser igual ao saldo inicial"

print("\n=== TODOS OS TESTES PASSARAM COM 100% DE SUCESSO! ===")
