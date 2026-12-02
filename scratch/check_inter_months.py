import sqlite3

DB_PATH = "financas_remodelacao.db"
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
    SELECT strftime('%Y-%m', data) as mes, count(*), sum(valor)
    FROM transacoes
    WHERE (conta_id = 40 OR conta LIKE '%Inter Aparecida%')
    GROUP BY strftime('%Y-%m', data)
    ORDER BY mes
""")
for r in cur.fetchall():
    print(r)

conn.close()

