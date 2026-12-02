import sqlite3
import datetime
import calendar

def testar_geracao_parcelas_futuras():
    conn = sqlite3.connect("financas_remodelacao.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT id, data, descricao, valor, categoria, subcategoria, conta, conta_id, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento
        FROM transacoes
        WHERE (conta_id IN (SELECT id FROM cartoes) OR conta IN (SELECT nome FROM cartoes))
          AND tipo = 'despesa'
          AND total_parcelas_compra > 1
          AND numero_parcela IS NOT NULL
          AND total_parcelas_compra IS NOT NULL
        ORDER BY id ASC
    """)
    compras = cur.fetchall()

    parcelas_a_gerar = []
    for c in compras:
        cid_tr = c["id"]
        num_atual = int(c["numero_parcela"])
        tot_parc = int(c["total_parcelas_compra"])
        if num_atual >= tot_parc:
            continue

        grp = c["grupo_parcelamento"] or f"cartao_compra_{cid_tr}"
        dt_atual = datetime.datetime.strptime(str(c["data"])[:10], "%Y-%m-%d").date()
        dia_venc = dt_atual.day

        # Descrição base sem o sufixo de parcela
        desc_limpa = c["descricao"].strip()
        # Remove sufixos como " - Parcela 04/10", " (04/10)", etc
        import re
        desc_base = re.sub(r'\s*[-•]\s*Parcela\s*\d+/\d+', '', desc_limpa, flags=re.IGNORECASE)
        desc_base = re.sub(r'\s*\(\d+/\d+\)', '', desc_base)
        desc_base = desc_base.strip()

        for p in range(num_atual + 1, tot_parc + 1):
            offset_meses = p - num_atual
            m_calc = dt_atual.month + offset_meses
            ano_p = dt_atual.year + ((m_calc - 1) // 12)
            mes_p = ((m_calc - 1) % 12) + 1
            max_d = calendar.monthrange(ano_p, mes_p)[1]
            dia_p = min(dia_venc, max_d)
            dt_p = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"

            # Descrição pode manter o padrão ou base
            desc_p = f"{desc_base} - Parcela {p:02d}/{tot_parc:02d}"

            parcelas_a_gerar.append({
                "origem_id": cid_tr,
                "grupo_parcelamento": grp,
                "numero_parcela": p,
                "total_parcelas_compra": tot_parc,
                "data": dt_p,
                "descricao": desc_p,
                "descricao_limpa": desc_base,
                "valor": float(c["valor"]),
                "categoria": c["categoria"],
                "subcategoria": c["subcategoria"] or "",
                "conta": c["conta"],
                "conta_id": c["conta_id"],
                "titular": c["titular"] or "Carlos",
                "pago": 0,
                "afeta_saldo_bancario": 0
            })

    print(f"Total de parcelas futuras calculadas: {len(parcelas_a_gerar)}")
    for p in parcelas_a_gerar:
        print(f" -> Parcela {p['numero_parcela']}/{p['total_parcelas_compra']} | Data={p['data']} | Val=R${p['valor']:.2f} | {p['descricao']} | Titular={p['titular']}")

    conn.close()

testar_geracao_parcelas_futuras()

