# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()
cur.execute("PRAGMA table_info(transacoes)")
for r in cur.fetchall():
    print(r)
conn.close()

