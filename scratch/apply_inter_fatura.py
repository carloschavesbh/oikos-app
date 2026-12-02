import sqlite3
import os

DB_PATH = "financas_remodelacao.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# 1. Inspecionar colunas de transacoes
cur.execute("PRAGMA table_info(transacoes)")
columns = [row[1] for row in cur.fetchall()]
print("Colunas de transacoes:", columns)

# 2. Inspecionar registros atuais de nov/2026 para conta_id=40 ou Cartão Inter
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, pago, numero_parcela, total_parcelas_compra, titular, grupo_parcelamento
    FROM transacoes
    WHERE strftime('%Y-%m', data) = '2026-11'
      AND (conta_id = 40 OR conta LIKE '%Inter Aparecida%')
""")
rows = cur.fetchall()
print(f"\nRegistros encontrados em 2026-11 ({len(rows)}):")
for r in rows:
    print(r)

conn.close()

