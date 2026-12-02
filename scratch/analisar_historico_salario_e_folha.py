# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

print("=== HISTÓRICO DE SALÁRIO FERNANDA E FOLHA EM 2026 ===")
cur.execute("""
    SELECT id, data, descricao, valor, tipo, categoria, conta, conta_id, pago, status_pagamento, afeta_saldo_bancario
    FROM transacoes
    WHERE (descricao LIKE '%Salário Fernanda%' OR descricao LIKE '%Salario Fernanda%'
           OR descricao LIKE '%Plano de Saúde%' OR descricao LIKE '%Odonto%'
           OR descricao LIKE '%Crediserv%' OR descricao LIKE '%CrediServ%')
      AND data >= '2026-05-01'
    ORDER BY data ASC
""")
for r in cur.fetchall():
    print(f"ID {r[0]} | {r[1]} | {r[2]:<40} | R$ {r[3]:>8.2f} | {r[4]} | Cat: {r[5]} | Conta: {r[6]} (ID {r[7]}) | Pago: {r[8]} ({r[9]}) | AfetaSaldo: {r[10]}")

conn.close()

