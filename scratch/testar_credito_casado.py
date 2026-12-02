import sys
import os
import sqlite3
from decimal import Decimal

sys.path.insert(0, os.path.abspath("."))
sys.stdout.reconfigure(encoding='utf-8')

from web_app import app, converter_valor_monetario
import saldo_service
from fastapi.testclient import TestClient

client = TestClient(app)

print("=== 1. TESTE DO CÁLCULO REVERSO DE JUROS (750.00 e 892.52) ===")
base = Decimal("750.00")
total = Decimal("892.52")
juros = total - base
assert juros == Decimal("142.52"), f"Juros esperado 142.52, obtido {juros}"
print(f"✓ Base: R$ {base} | Total: R$ {total} -> Juros exato: R$ {juros}")

print("\n=== 2. VERIFICAÇÃO DO SALDO DO MERCADO PAGO ANTES DA OPERAÇÃO ===")
conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
saldo_antes = saldo_service.calcular_saldo_conta(conn, 1)
saldo_mp_antes = Decimal(str(saldo_antes["saldo_atual"]))
print(f"Saldo Mercado Pago (antes): R$ {saldo_mp_antes:.2f}")
conn.close()

print("\n=== 3. ENVIO DO PAYLOAD CASADO PARA A API /api/cartoes/compras ===")
payload = {
    "cartao_id": 40,
    "valor": 750.00,
    "juros": 142.52,
    "total_fatura": 892.52,
    "data_compra": "2026-11-06",
    "descricao": "Empréstimo Pix Crédito Inter",
    "categoria": "Empréstimos",
    "responsavel": "Carlos",
    "parcelas": 1,
    "fatura_destino": "atual",
    "creditar_receita": True,
    "conta_destino_id": 1,
    "categoria_receita": "Empréstimo / Aporte",
    "descricao_receita": "Empréstimo Pix Cartão - Cartão Inter Aparecida"
}

resp = client.post("/api/cartoes/compras", json=payload)
assert resp.status_code == 200, f"Erro na requisição: {resp.text}"
res_json = resp.json()
print("Resposta da API:", res_json)
assert res_json.get("sucesso") is True
ids_criados = res_json.get("transacoes_ids", [])
assert len(ids_criados) >= 2, f"Esperado ao menos 2 transações (despesa + receita), obtido {len(ids_criados)}"
id_despesa = ids_criados[0]
id_receita = ids_criados[1]
print(f"✓ Transações criadas com sucesso: Despesa ID {id_despesa}, Receita ID {id_receita}")

print("\n=== 4. VERIFICAÇÃO NA BASE DE DADOS ===")
conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# 4.1 Despesa no Cartão
cur.execute("SELECT * FROM transacoes WHERE id = ?", (id_despesa,))
desp_row = cur.fetchone()
assert desp_row is not None
assert desp_row["tipo"] == "despesa"
assert desp_row["conta_id"] == 40
assert float(desp_row["valor"]) == 892.52, f"Valor esperado 892.52, obtido {desp_row['valor']}"
assert float(desp_row["juros"]) == 142.52, f"Juros esperado 142.52, obtido {desp_row['juros']}"
assert desp_row["pago"] == 0
assert desp_row["afeta_saldo_bancario"] == 0
print(f"✓ Despesa na fatura do cartão: ID {id_despesa} | R$ {desp_row['valor']} (Juros: R$ {desp_row['juros']}) | Status: Na Fatura")

# 4.2 Receita na Conta Mercado Pago
cur.execute("SELECT * FROM transacoes WHERE id = ?", (id_receita,))
rec_row = cur.fetchone()
assert rec_row is not None
assert rec_row["tipo"] == "receita"
assert rec_row["conta_id"] == 1
assert float(rec_row["valor"]) == 750.00, f"Valor esperado 750.00, obtido {rec_row['valor']}"
assert rec_row["pago"] == 1
assert rec_row["afeta_saldo_bancario"] == 1
print(f"✓ Receita creditada no Mercado Pago: ID {id_receita} | R$ {rec_row['valor']} | Pago: {rec_row['pago']}")

# 4.3 Saldo do Mercado Pago após a operação
saldo_depois = saldo_service.calcular_saldo_conta(conn, 1)
saldo_mp_depois = Decimal(str(saldo_depois["saldo_atual"]))
diferenca_saldo = saldo_mp_depois - saldo_mp_antes
print(f"Saldo Mercado Pago (depois): R$ {saldo_mp_depois:.2f}")
print(f"Diferença no saldo do Mercado Pago: +R$ {diferenca_saldo:.2f}")
assert diferenca_saldo == Decimal("750.00"), f"Diferença esperada +750.00, obtida {diferenca_saldo}"
print("✓ Saldo do Mercado Pago aumentou rigorosamente em +R$ 750,00!")

print("\n=== 5. LIMPEZA DOS REGISTROS DE TESTE DA OPERAÇÃO CASADA ===")
# Remove os registros do teste automatizado para restaurar o estado original da base
cur.execute("DELETE FROM transacoes WHERE id IN (?, ?)", (id_despesa, id_receita))
conn.commit()

saldo_restaurado = saldo_service.calcular_saldo_conta(conn, 1)
assert Decimal(str(saldo_restaurado["saldo_atual"])) == saldo_mp_antes
print("✓ Base de dados restaurada com sucesso ao estado inicial!")
conn.close()

print("\nTODOS OS REQUISITOS FORAM VALIDADOS COM 100% DE SUCESSO!")

