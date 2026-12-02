import sys

# 1. ATUALIZAR web_app.py
with open('web_app.py', 'r', encoding='utf-8') as f:
    web = f.read()

alvo_mes_padrao = '''    if ano is None:
        ano = hoje.year
    if mes is None or mes < 1 or mes > 12:
        mes = hoje.month'''

subst_mes_padrao = '''    if mes is None and ano is None:
        cur_chk = conn.cursor()
        if c:
            cur_chk.execute("SELECT dia_fechamento FROM cartoes WHERE id = ?", (c,))
            r_chk = cur_chk.fetchone()
            dia_fech_padrao = int(r_chk[0]) if r_chk and r_chk[0] else 1
        else:
            cur_chk.execute("SELECT dia_fechamento FROM cartoes ORDER BY id ASC LIMIT 1")
            r_chk = cur_chk.fetchone()
            dia_fech_padrao = int(r_chk[0]) if r_chk and r_chk[0] else 1

        # Se já passou do fechamento deste mês (ex: hoje > 01/11), fatura aberta padrão é o próximo ciclo (Dezembro/2026)
        if hoje.day >= dia_fech_padrao:
            if hoje.month == 12:
                mes = 1
                ano = hoje.year + 1
            else:
                mes = hoje.month + 1
                ano = hoje.year
        else:
            mes = hoje.month
            ano = hoje.year
    else:
        if ano is None:
            ano = hoje.year
        if mes is None or mes < 1 or mes > 12:
            mes = hoje.month'''

assert alvo_mes_padrao in web, 'Alvo mes padrao nao encontrado em web_app.py'
web = web.replace(alvo_mes_padrao, subst_mes_padrao, 1)

# Agora no loop de cartões em web_app.py, adicionar agrupamento de categorias para o Donut Chart
alvo_loop_crd = '''        lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0
        pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)
        total_pago = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 1)
        total_pendente = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 0)'''

subst_loop_crd = '''        lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0
        pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)
        total_pago = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 1)
        total_pendente = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 0)

        # Agrupamento de Gastos por Categoria da Fatura para Donut Chart
        PALETA_CORES_DONUT = [
            "#10b981", "#3b82f6", "#f59e0b", "#8b5cf6",
            "#ec4899", "#06b6d4", "#f97316", "#64748b"
        ]
        gastos_por_cat = {}
        for it in compras:
            c_nome = (it.get("categoria") or "Outros").strip()
            gastos_por_cat[c_nome] = gastos_por_cat.get(c_nome, 0.0) + float(it.get("valor") or 0.0)

        categorias_fatura = []
        offset_donut = 0.0
        for idx, (cat_nome, cat_val) in enumerate(sorted(gastos_por_cat.items(), key=lambda x: x[1], reverse=True)):
            pct = (cat_val / tot_fatura * 100.0) if tot_fatura > 0 else 0.0
            cor = PALETA_CORES_DONUT[idx % len(PALETA_CORES_DONUT)]
            categorias_fatura.append({
                "categoria": cat_nome,
                "valor": cat_val,
                "pct": round(pct, 1),
                "cor": cor,
                "dasharray": f"{pct:.2f} {max(0.0, 100.0 - pct):.2f}",
                "dashoffset": f"{-offset_donut:.2f}"
            })
            offset_donut += pct'''

assert alvo_loop_crd in web, 'Alvo loop crd nao encontrado em web_app.py'
web = web.replace(alvo_loop_crd, subst_loop_crd, 1)

# Adicionar categorias_fatura em c_info
alvo_c_info = '''            "titular": titular_cartao,
            "icone": icone_cartao,
            "compras": compras
        }'''

subst_c_info = '''            "titular": titular_cartao,
            "icone": icone_cartao,
            "compras": compras,
            "categorias_fatura": categorias_fatura
        }'''

assert alvo_c_info in web, 'Alvo c_info nao encontrado em web_app.py'
web = web.replace(alvo_c_info, subst_c_info, 1)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(web)

print('SUCCESS: web_app.py atualizado com ciclo padrao e donut data!')

