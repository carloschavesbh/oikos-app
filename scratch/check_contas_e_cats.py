import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()
cur.execute("""
    SELECT id, nome, tipo
    FROM contas_config
    WHERE COALESCE(tipo, '') != 'cofrinho'
    ORDER BY id ASC
""")
rows = cur.fetchall()
print("Contas ativas encontradas:")
for r in rows:
    print(r)

cur.execute("""
    SELECT DISTINCT categoria
    FROM transacoes
    WHERE tipo = 'receita' AND categoria IS NOT NULL
    ORDER BY categoria ASC
""")
cats = [r[0] for r in cur.fetchall() if r[0]]
print("\nCategorias de receita encontradas:")
print(cats)

conn.close()

