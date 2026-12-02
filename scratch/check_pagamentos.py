import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT * FROM pagamentos_despesas WHERE transacao_id BETWEEN 2720 AND 2728")
cols = [d[0] for d in c.description]
print("Cols:", cols)
for r in c.fetchall():
    print(r)

