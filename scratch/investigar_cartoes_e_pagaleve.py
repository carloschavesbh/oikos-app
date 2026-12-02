# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

# 1. Tabela cartoes
cur.execute("PRAGMA table_info(cartoes)")
cols_cartoes = [r[1] for r in cur.fetchall()]
print("Colunas de cartoes:", cols_cartoes)
cur.execute("SELECT * FROM cartoes")
for c in cur.fetchall():
    print(" Cartão:", dict(zip(cols_cartoes, c)))

# 2. Pesquisar transações de cartão em transacoes
cur.execute("PRAGMA table_info(transacoes)")
cols_tx = [r[1] for r in cur.fetchall()]
print("\nColunas de transacoes:", cols_tx)

cur.execute("""
    SELECT DISTINCT categoria
    FROM transacoes
    WHERE categoria LIKE '%Cart%' OR categoria LIKE '%Fatura%'
""")
print("\nCategorias de cartão:", cur.fetchall())

# Verificar se existe cartao_id ou fatura em transacoes
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, conta_id, grupo_parcelamento, titular
    FROM transacoes
    WHERE descricao LIKE '%Cartão%' OR descricao LIKE '%fatura%' OR categoria LIKE '%Cartão%'
    LIMIT 10
""")
print("\nAmostra transações de cartão:")
for r in cur.fetchall():
    print(r)

# 3. Paga Leve
cur.execute("PRAGMA table_info(pagaleve_compras)")
cols_plc = [r[1] for r in cur.fetchall()]
print("\nColunas de pagaleve_compras:", cols_plc)

cur.execute("PRAGMA table_info(pagaleve_contas)")
cols_pl_contas = [r[1] for r in cur.fetchall()]
print("Colunas de pagaleve_contas:", cols_pl_contas)
cur.execute("SELECT * FROM pagaleve_contas")
print("Contas Paga Leve:", cur.fetchall())

cur.execute("""
    SELECT id, data, descricao, valor, grupo_parcelamento, titular, pago, status_pagamento
    FROM transacoes
    WHERE grupo_parcelamento LIKE 'pagaleve%' OR descricao LIKE '%Paga Leve%'
    ORDER BY data DESC
    LIMIT 15
""")
print("\nAmostra transações Paga Leve em transacoes:")
for r in cur.fetchall():
    print(r)

conn.close()

