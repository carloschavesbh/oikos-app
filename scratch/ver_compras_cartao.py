# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, pago, numero_parcela, total_parcelas_compra, titular
    FROM transacoes
    WHERE conta = 'Cartão Inter Aparecida' OR conta_id = 40 OR descricao LIKE '%Inter Aparecida%'
""")
rows = cur.fetchall()
print(f"Total de compras encontradas: {len(rows)}")
for r in rows:
    print(dict(r))

