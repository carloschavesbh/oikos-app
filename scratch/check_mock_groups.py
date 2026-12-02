import sqlite3

DB_PATH = "financas_remodelacao.db"
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
    SELECT id, data, descricao, valor, grupo_parcelamento
    FROM transacoes
    WHERE grupo_parcelamento IN ('cartao_compra_47', 'cartao_compra_48', 'cartao_compra_49')
    ORDER BY id
""")
rows = cur.fetchall()
print(f"Total de registros desses 3 grupos: {len(rows)}")
for r in rows:
    print(r)

conn.close()

