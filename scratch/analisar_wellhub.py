import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra, ref_externa
    FROM transacoes
    WHERE descricao LIKE '%Wellhub%' OR descricao LIKE '%WellHub%'
    ORDER BY id ASC
""")
rows = cur.fetchall()
print(f"Total Wellhub transactions: {len(rows)}")
for r in rows:
    print(r)

