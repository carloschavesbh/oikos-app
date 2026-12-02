import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("PRAGMA table_info(cartoes)")
print("Colunas de cartoes:", [dict(r) for r in cur.fetchall()])

cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%cart%'")
print("Tabelas com cart:", [r[0] for r in cur.fetchall()])

