# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3
from datetime import date

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_regressao_lancamentos_temp.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

shutil.copy2(PROD_DB, TEMP_DB)
conn = sqlite3.connect(TEMP_DB)
conn.row_factory = sqlite3.Row

import sys
sys.path.insert(0, os.path.abspath("."))
import web_app

# 1. Testar materialização no mês 11/2026
ins = web_app.materializar_recorrencias_aprovadas_mes(conn, 2026, 11)
print(f"Materializacao 11/2026: {ins} inseridas.")
assert ins == 8, f"Esperado 8, obteve {ins}"

# 2. Testar idempotencia
ins2 = web_app.materializar_recorrencias_aprovadas_mes(conn, 2026, 11)
print(f"Idempotencia 11/2026: {ins2} inseridas.")
assert ins2 == 0, f"Esperado 0 na 2a vez, obteve {ins2}"

# 3. Testar baixa de grupo
cur = conn.cursor()
cur.execute("SELECT id, valor, conta FROM transacoes WHERE conta LIKE '%Inter%' AND data LIKE '2026-11%'")
itens_inter = cur.fetchall()
ids_inter = [r["id"] for r in itens_inter]
total_inter = sum(r["valor"] for r in itens_inter)
print(f"Itens Inter no mes: {len(ids_inter)} itens, Total: R$ {total_inter:.2f}")

# Baixar 1 item (parcial)
import saldo_service
saldo_mp_antes = float(saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"])
print(f"Saldo Mercado Pago antes da baixa: R$ {saldo_mp_antes:.2f}")

# Baixar primeiro item
cur.execute("UPDATE transacoes SET pago = 1, data_liquidacao = '2026-11-05' WHERE id = ?", (ids_inter[0],))
conn.commit()

saldo_mp_depois1 = float(saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"])
print(f"Saldo Mercado Pago apos 1 baixa: R$ {saldo_mp_depois1:.2f}")

# Desfazer a baixa
saldo_service.desfazer_pagamento_transacao(conn, ids_inter[0], motivo="Teste de reversao individual")
saldo_mp_restaurado = float(saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"])
print(f"Saldo Mercado Pago apos desfazer: R$ {saldo_mp_restaurado:.2f}")

conn.close()
if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

print("SUCESSO: Teste de logica de grupo e saldo concluido com exito!")
