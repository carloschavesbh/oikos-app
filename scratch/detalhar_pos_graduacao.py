# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()
cur.execute("SELECT id, data, descricao, valor, pago, status_pagamento FROM transacoes WHERE descricao LIKE '%gradua%' ORDER BY data ASC")
rows = cur.fetchall()
print(f"Total de registros de graduação/pós no banco: {len(rows)}")
for r in rows:
    print(r)
conn.close()

