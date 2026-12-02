import sys, json, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.getcwd())

import web_app

print("CATEGORIAS_SUBCATEGORIAS in web_app.py:")
for k, v in web_app.CATEGORIAS_SUBCATEGORIAS.items():
    print(f"  '{k}': {v}")

import sqlite3
conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT DISTINCT categoria FROM transacoes ORDER BY categoria")
cats_db = [r[0] for r in c.fetchall() if r[0]]
print("\nDistinct categorias in transacoes:", cats_db)

try:
    c.execute("SELECT * FROM grupos_categoria")
    print("\ngrupos_categoria:", c.fetchall()[:10])
except Exception as e:
    print("grupos_categoria err:", e)

try:
    c.execute("SELECT * FROM subcategorias")
    print("\nsubcategorias:", c.fetchall()[:10])
except Exception as e:
    print("subcategorias err:", e)
