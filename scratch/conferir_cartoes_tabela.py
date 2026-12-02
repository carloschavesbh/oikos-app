import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cur.execute("PRAGMA table_info(cartoes)")
print("Cols in cartoes:")
for col in cur.fetchall():
    print(col)

cur.execute("SELECT id, nome, cor FROM cartoes")
print("\nRows in cartoes:")
for row in cur.fetchall():
    print(row)

