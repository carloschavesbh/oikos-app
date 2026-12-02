import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, ref_externa, grupo_parcelamento
    FROM transacoes
    WHERE (conta_id = 40 OR conta LIKE '%Inter Aparecida%' OR descricao LIKE '%Inter Aparecida%')
      AND data LIKE '2026-11%'
    ORDER BY id
""")
rows = cur.fetchall()
print(f"Transações encontradas em Novembro/2026 ({len(rows)}):")
for r in rows:
    print(dict(r))

# Verificar se houve algum pagamento de fatura recente
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, pago, status_pagamento, ref_externa
    FROM transacoes
    WHERE descricao LIKE '%Fatura%' OR categoria LIKE '%Fatura%'
    ORDER BY id DESC LIMIT 10
""")
print("\nÚltimos pagamentos/faturas registradas:")
for r in cur.fetchall():
    print(dict(r))

conn.close()

