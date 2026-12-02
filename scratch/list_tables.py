import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [t[0] for t in cur.fetchall()]
print("Tabelas no banco:")
for t in sorted(tables):
    print(" -", t)
conn.close()

