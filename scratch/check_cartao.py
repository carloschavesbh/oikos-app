import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT * FROM cartoes")
print("Cartoes cols:", [d[0] for d in c.description])
for r in c.fetchall():
    print(r)

c.execute("SELECT * FROM contas_config")
print("\nContas cols:", [d[0] for d in c.description])
for r in c.fetchall():
    print(r)
