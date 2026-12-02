# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute('SELECT * FROM cartoes')
cartoes = cur.fetchall()
for c in cartoes:
    print('Cartão:', dict(c))

cur.execute("""
    SELECT id, data, descricao, valor, tipo, categoria, conta, conta_id, cartao_credito_id, 
           numero_parcela, total_parcelas_compra, titular, status_pagamento, pago, data_fatura
    FROM transacoes 
    WHERE cartao_credito_id IS NOT NULL OR conta LIKE '%inter%' OR conta LIKE '%cartão%' OR descricao LIKE '%lava e seca%'
    LIMIT 10
""")
for t in cur.fetchall():
    print('Transacao:', dict(t))

# Esquema de transações
cur.execute("PRAGMA table_info(transacoes)")
cols = [r["name"] for r in cur.fetchall()]
print("Colunas de transacoes:", cols)

