# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

def analisar_mes(mes_str):
    print(f"\n==================== MÊS {mes_str} ====================")
    cur.execute("""
        SELECT id, data, descricao, valor, tipo, categoria, conta, conta_id, grupo_parcelamento, titular, pago, status_pagamento
        FROM transacoes
        WHERE data LIKE ?
        ORDER BY data ASC
    """, (f"{mes_str}-%",))
    rows = cur.fetchall()
    print(f"Total transações: {len(rows)}")
    
    pl_rows = []
    cc_rows = []
    outros_rows = []
    
    for r in rows:
        desc = r[2] or ""
        grp = r[8] or ""
        cat = r[5] or ""
        conta = r[6] or ""
        
        is_pl = bool("pagaleve" in grp.lower() or "paga leve" in desc.lower())
        is_cc = bool("cartão" in conta.lower() or "cartao" in conta.lower() or "inter aparecida" in desc.lower() or cat == "Pagamento de fatura")
        
        if is_pl:
            pl_rows.append(r)
        elif is_cc:
            cc_rows.append(r)
        else:
            outros_rows.append(r)
            
    print(f"  Paga Leve: {len(pl_rows)} itens")
    for p in pl_rows[:5]:
        print(f"    PL: {p[1]} | {p[2]} | R$ {p[3]:.2f} | Titular: {p[9]} | Pago: {p[10]} ({p[11]})")
        
    print(f"  Cartão de Crédito / Faturas: {len(cc_rows)} itens")
    for c in cc_rows[:5]:
        print(f"    CC: {c[1]} | {c[2]} | R$ {c[3]:.2f} | Conta: {c[6]} | Pago: {c[10]} ({c[11]})")
        
    print(f"  Outras Contas / Receitas / Despesas: {len(outros_rows)} itens")

analisar_mes("2026-10")
analisar_mes("2026-11")
analisar_mes("2026-12")

conn.close()

