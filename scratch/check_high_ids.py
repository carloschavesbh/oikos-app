import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT * FROM transacoes WHERE id >= 2720")
cols = [d[0] for d in c.description]
for r in c.fetchall():
    print(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[9], r[11])

