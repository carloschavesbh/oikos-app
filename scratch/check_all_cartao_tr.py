import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("""
    SELECT id, data, descricao, valor, numero_parcela, total_parcelas_compra, conta, conta_id, grupo_parcelamento, titular
    FROM transacoes
    WHERE conta_id IN (SELECT id FROM cartoes) 
       OR conta IN (SELECT nome FROM cartoes)
       OR conta LIKE '%inter%'
       OR conta LIKE '%cartao%'
    ORDER BY id
""")
rows = cur.fetchall()
print(f"Total de compras de cartão encontradas: {len(rows)}")
for r in rows:
    print(dict(r))

conn.close()

