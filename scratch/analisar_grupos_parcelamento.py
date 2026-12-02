# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

print("=== VERIFICAR COMPRAS PARCELADAS E PAGA LEVE NO BANCO ===")
cur.execute("""
    SELECT DISTINCT grupo_parcelamento, count(*), min(data), max(data)
    FROM transacoes
    WHERE grupo_parcelamento IS NOT NULL AND grupo_parcelamento != ''
    GROUP BY grupo_parcelamento
""")
grupos = cur.fetchall()
print(f"Total de grupos de parcelamento encontrados: {len(grupos)}")
for g in grupos:
    cur.execute("""
        SELECT id, data, descricao, valor, pago, status_pagamento, numero_parcela, total_parcelas_compra
        FROM transacoes
        WHERE grupo_parcelamento = ?
        ORDER BY data ASC
    """, (g[0],))
    txs = cur.fetchall()
    futuras = [t for t in txs if t[1] >= '2026-11-01']
    ultimo = txs[-1]
    print(f"\nGrupo: '{g[0]}' | Total txs: {len(txs)} | Período: {g[2]} a {g[3]}")
    print(f"  Última parcela: {ultimo[1]} | {ultimo[2]} | R$ {ultimo[3]:.2f} | Parc: {ultimo[6]}/{ultimo[7]} | Pago: {ultimo[4]}")
    print(f"  Futuras (>= 2026-11-01): {len(futuras)}")
    for f in futuras:
        print(f"    -> ID {f[0]} | {f[1]} | {f[2]} | R$ {f[3]:.2f} | Parc {f[6]}/{f[7]} | Pago: {f[4]}")

conn.close()

