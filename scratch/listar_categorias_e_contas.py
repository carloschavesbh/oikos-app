# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE categoria IS NOT NULL AND TRIM(categoria) != '' ORDER BY categoria")
cats = [r["categoria"] for r in cur.fetchall()]

cur.execute("SELECT id, nome, tipo FROM contas_config ORDER BY id")
contas = [dict(r) for r in cur.fetchall()]

cur.execute("SELECT id, nome FROM cartoes ORDER BY id")
cartoes = [dict(r) for r in cur.fetchall()]

conn.close()
print("Categorias no banco:", cats)
print("Contas:", [(c["id"], c["nome"], c["tipo"]) for c in contas])
print("Cartões:", [(c["id"], c["nome"]) for c in cartoes])

