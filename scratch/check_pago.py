import sqlite3
conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, descricao, pago FROM transacoes WHERE conta_id = 40 AND strftime('%Y-%m', data) = '2026-11'")
for r in c.fetchall():
    print(r)

