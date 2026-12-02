import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT id, data, descricao, valor, tipo, categoria, conta, numero_parcela, total_parcelas_compra FROM transacoes WHERE data BETWEEN '2026-12-01' AND '2026-12-31'")
rows = cur.fetchall()
print(f"Total de transações em Dez/26: {len(rows)}")
for r in rows:
    print(dict(r))

# E em Novembro/2026 quais compras de cartão existem?
cur.execute("SELECT id, data, descricao, valor, numero_parcela, total_parcelas_compra, conta FROM transacoes WHERE conta LIKE '%Inter Aparecida%' OR conta_id = 40")
print("\nCompras Cartão Inter Aparecida existentes:")
for r in cur.fetchall():
    print(dict(r))

conn.close()

