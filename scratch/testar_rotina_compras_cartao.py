import sqlite3
import datetime
import calendar

def simular_criacao_compra(cartao_id, descricao, valor_total, data_compra, categoria, subcategoria, responsavel, parcelas, fatura_destino):
    conn = sqlite3.connect("financas_remodelacao.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    cur.execute("SELECT id, nome, dia_fechamento, dia_vencimento, titular FROM cartoes WHERE id = ?", (cartao_id,))
    crd = cur.fetchone()
    if not crd:
        conn.close()
        return {"sucesso": False, "erro": "Cartão não encontrado"}
        
    dia_fech = int(crd["dia_fechamento"] or 1)
    dia_venc = int(crd["dia_vencimento"] or 7)
    
    dt_c = datetime.datetime.strptime(data_compra, "%Y-%m-%d").date()
    deslocamento_inicial = 1 if fatura_destino == "proxima" else 0
    
    ano_base = dt_c.year
    mes_base = dt_c.month + deslocamento_inicial
    ano_base += (mes_base - 1) // 12
    mes_base = ((mes_base - 1) % 12) + 1
    
    val_parcela = round(valor_total / parcelas, 2)
    dif = round(valor_total - (val_parcela * parcelas), 2)
    val_1 = round(val_parcela + dif, 2)
    
    grupo = f"cartao_{cartao_id}_{int(datetime.datetime.now().timestamp())}" if parcelas > 1 else None
    
    parcelas_geradas = []
    for i in range(1, parcelas + 1):
        desloc = i - 1
        m_calc = mes_base + desloc
        ano_p = ano_base + ((m_calc - 1) // 12)
        mes_p = ((m_calc - 1) % 12) + 1
        max_d = calendar.monthrange(ano_p, mes_p)[1]
        dia_p = min(dia_venc, max_d)
        dt_venc = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"
        v_p = val_1 if i == 1 else val_parcela
        d_p = f"{descricao} ({i:02d}/{parcelas:02d})" if parcelas > 1 else descricao
        
        parcelas_geradas.append({
            "data": dt_venc,
            "descricao": d_p,
            "valor": v_p,
            "tipo": "despesa",
            "categoria": categoria,
            "subcategoria": subcategoria,
            "conta": crd["nome"],
            "conta_id": crd["id"],
            "pago": 0,
            "afeta_saldo_bancario": 0,
            "titular": responsavel or crd["titular"] or "Carlos",
            "numero_parcela": i,
            "total_parcelas_compra": parcelas,
            "grupo_parcelamento": grupo,
            "status_pagamento": "pendente"
        })
        
    conn.close()
    return {"sucesso": True, "parcelas": parcelas_geradas}

# Teste 1: 3x Fatura Atual (Data da compra: 2026-11-03)
res1 = simular_criacao_compra(40, "Compra Supermercado", 300.0, "2026-11-03", "Alimentação", "Supermercado", "Carlos", 3, "atual")
print("=== TESTE 1: 3x ATUAL ===")
for p in res1["parcelas"]:
    print(f"Parcela {p['numero_parcela']}/{p['total_parcelas_compra']}: Data={p['data']} | Desc={p['descricao']} | Val=R${p['valor']:.2f} | Titular={p['titular']}")

# Teste 2: 2x Próxima Fatura
res2 = simular_criacao_compra(40, "Curso Online", 200.0, "2026-11-03", "Educação", "Cursos", "Fernanda", 2, "proxima")
print("\n=== TESTE 2: 2x PRÓXIMA FATURA ===")
for p in res2["parcelas"]:
    print(f"Parcela {p['numero_parcela']}/{p['total_parcelas_compra']}: Data={p['data']} | Desc={p['descricao']} | Val=R${p['valor']:.2f} | Titular={p['titular']}")

# Teste 3: 1x À vista
res3 = simular_criacao_compra(40, "Farmácia", 89.90, "2026-11-03", "Saúde", "Medicamentos", "Aparecida", 1, "atual")
print("\n=== TESTE 3: 1x À VISTA ===")
for p in res3["parcelas"]:
    print(f"Parcela {p['numero_parcela']}/{p['total_parcelas_compra']}: Data={p['data']} | Desc={p['descricao']} | Val=R${p['valor']:.2f} | Titular={p['titular']}")

