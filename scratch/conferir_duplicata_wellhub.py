import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cur.execute("SELECT id, data, descricao, valor, ref_externa FROM transacoes WHERE id IN (21, 2670)")
for row in cur.fetchall():
    print(row)

