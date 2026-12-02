import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

# 1. Procurar por 312 em toda a base
cur.execute("SELECT id, data, descricao, valor, categoria, conta, conta_id, ref_externa, grupo_parcelamento FROM transacoes WHERE valor BETWEEN 310 AND 314")
print("Transações com valor ~312:")
for r in cur.fetchall():
    print(r)

# 2. Procurar todas as transações em 2026-10 para Inter Aparecida
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, ref_externa, grupo_parcelamento
    FROM transacoes
    WHERE (conta_id = 40 OR conta LIKE '%Inter%')
      AND data LIKE '2026-10%'
""")
print("\nTransações do Inter em 2026-10:")
for r in cur.fetchall():
    print(r)

# 3. Procurar todas as transações de Inter em qualquer data
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, ref_externa, grupo_parcelamento, numero_parcela, total_parcelas_compra, titular
    FROM transacoes
    WHERE (conta_id = 40 OR conta LIKE '%Inter%')
    ORDER BY data ASC, id ASC
""")
print("\nTodas as transações do Inter:")
for r in cur.fetchall():
    print(r)

conn.close()

