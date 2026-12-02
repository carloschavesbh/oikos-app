# -*- coding: utf-8 -*-
import sqlite3
import json

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

# 1. Verificar tabelas do banco
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print("Tabelas no DB:", tables)

# 2. Pesquisar compromissos em transacoes
termos = [
    "Copasa", "CEMIG", "Cemig", "Claro", "Pós-graduação", "Pos-graduacao",
    "YouCine", "Wellhub", "Audible", "Odonto", "Saúde", "Saude", "Unimed",
    "Crediserv", "CrediServ", "Acordo BV", "BV", "Paga Leve", "Pagaleve"
]

print("\n=== PESQUISA DE COMPROMISSOS EM TRANSACOES ===")
for t in termos:
    cur.execute("""
        SELECT id, data, descricao, valor, tipo, categoria, subcategoria, pago, status_pagamento, grupo_parcelamento, numero_parcela, total_parcelas_compra
        FROM transacoes
        WHERE descricao LIKE ? OR categoria LIKE ?
        ORDER BY data DESC
        LIMIT 5
    """, (f"%{t}%", f"%{t}%"))
    rows = cur.fetchall()
    print(f"\n--- Termo: '{t}' (Encontrados: {len(rows)}) ---")
    for r in rows:
        print(f"ID {r[0]} | {r[1]} | {r[2]} | R$ {r[3]:.2f} | {r[4]} | Cat: {r[5]} | Pago: {r[7]} | Status: {r[8]} | Grp: {r[9]} | Parc: {r[10]}/{r[11]}")

conn.close()

