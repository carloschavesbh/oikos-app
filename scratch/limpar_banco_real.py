import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()
cur.execute("DELETE FROM transacoes WHERE descricao LIKE '%Teste Automatizado%' OR descricao LIKE '%Droga Raia Teste%'")
deleted_tr = cur.rowcount
cur.execute("DELETE FROM pagaleve_compras WHERE descricao LIKE '%Teste Automatizado%' OR descricao LIKE '%Droga Raia Teste%'")
deleted_pl = cur.rowcount
conn.commit()
conn.close()
print(f"Limpeza no banco real: {deleted_tr} transacoes e {deleted_pl} compras removidas.")

