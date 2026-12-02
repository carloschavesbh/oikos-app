# -*- coding: utf-8 -*-
import sqlite3
import os

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("--- TABELAS PAGALEVE ---")
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name LIKE '%pagaleve%'")
for r in cur.fetchall():
    print(f"\nTabela: {r['name']}")
    print(r['sql'])

print("\n--- COMPRAS PAGALEVE EXISTENTES ---")
cur.execute("SELECT * FROM pagaleve_compras LIMIT 5")
for r in cur.fetchall():
    print(dict(r))

print("\n--- CONTAS PAGALEVE EXISTENTES ---")
cur.execute("SELECT * FROM pagaleve_contas LIMIT 5")
for r in cur.fetchall():
    print(dict(r))

print("\n--- TRANSACOES RELACIONADAS A PAGALEVE ---")
cur.execute("""
    SELECT id, data, descricao, categoria, valor, tipo, pago, conta, conta_id, titular
    FROM transacoes
    WHERE descricao LIKE '%paga leve%' OR descricao LIKE '%pagaleve%' OR categoria LIKE '%pagaleve%' OR conta LIKE '%pagaleve%'
    LIMIT 10
""")
for r in cur.fetchall():
    print(dict(r))

conn.close()

