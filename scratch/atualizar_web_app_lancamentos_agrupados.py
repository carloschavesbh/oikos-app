# -*- coding: utf-8 -*-
import os
import re

with open("web_app.py", "r", encoding="utf-8") as f:
    conteudo = f.read()

# Novo bloco da rota pagina_lancamentos
novo_bloco_lancamentos = '''@app.get("/lancamentos", response_class=HTMLResponse)
async def pagina_lancamentos(
    request: Request,
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None),
    periodo: Optional[str] = Query(None),
    filtro: Optional[str] = Query(None)
):
    conn = conectar_db()
    hoje = date.today()

    if periodo and "-" in periodo:
        try:
            parts = periodo.strip().split("-")
            ano = int(parts[0])
            mes = int(parts[1])
        except Exception:
            pass

    if ano is None:
        ano = hoje.year
    if mes is None or mes < 1 or mes > 12:
        mes = hoje.month

    MESES_PT = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    mes_nome = MESES_PT[mes]

    if mes == 1:
        mes_ant, ano_ant = 12, ano - 1
    else:
        mes_ant, ano_ant = mes - 1, ano

    if mes == 12:
        mes_prox, ano_prox = 1, ano + 1
    else:
        mes_prox, ano_prox = mes + 1, ano

    eh_mes_atual = (ano == hoje.year and mes == hoje.month)

    inicio_mes = f"{ano}-{mes:02d}-01"
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    fim_mes = f"{ano}-{mes:02d}-{ultimo_dia:02d}"

    # Materializar de forma idempotente as contas recorrentes cotidianas aprovadas
    try:
        materializar_recorrencias_aprovadas_mes(conn, ano, mes)
    except Exception as e:
        print(f"Aviso ao materializar recorrencias: {e}")

    # Lista para o dropdown de saltar meses (ano anterior, atual e próximo)
    opcoes_periodo = []
    anos_disp = sorted(list({hoje.year - 1, hoje.year, ano, ano + 1}))
    for a in anos_disp:
        for m in range(1, 13):
            opcoes_periodo.append({
                "valor": f"{a}-{m:02d}",
                "mes": m,
                "ano": a,
                "label": f"{MESES_PT[m]} {a}",
                "selecionado": (a == ano and m == mes)
            })

    cur = conn.cursor()
    cur.execute("PRAGMA table_info(transacoes)")
    cols_tr = [c["name"] for c in cur.fetchall()]
    if "data_liquidacao" not in cols_tr:
        cur.execute("ALTER TABLE transacoes ADD COLUMN data_liquidacao TEXT")
        conn.commit()
    if "subcategoria" not in cols_tr:
        cur.execute("ALTER TABLE transacoes ADD COLUMN subcategoria TEXT")
        conn.commit()

    # Identificar nomes de cartões cadastrados
    cur.execute("SELECT nome FROM cartoes")
    nomes_cartoes = set(r["nome"] for r in cur.fetchall())

    cur.execute("""
        SELECT id, COALESCE(data_liquidacao, data) as data_efetiva, data, data_liquidacao, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE (data >= ? AND data <= ?) OR (pago = 1 AND data_liquidacao >= ? AND data_liquidacao <= ?)
        ORDER BY COALESCE(data_liquidacao, data) DESC, id DESC
    """, (inicio_mes, fim_mes, inicio_mes, fim_mes))
    rows = cur.fetchall()

    hoje_str = hoje.strftime("%Y-%m-%d")
    tot_receitas = 0.0
    tot_despesas = 0.0

    # Mapa de abastecimentos vinculados para exibir badge de economia no extrato
    abast_map = {}
    try:
        cur.execute("PRAGMA table_info(veiculo_abastecimentos)")
        cols_ab = [c["name"] for c in cur.fetchall()]
        if "app_desconto" not in cols_ab:
            cur.execute("ALTER TABLE veiculo_abastecimentos ADD COLUMN app_desconto TEXT DEFAULT 'Nenhum'")
            conn.commit()
        cur.execute("""
            SELECT transacao_id, valor_bruto, valor_pago, desconto, litros, COALESCE(app_desconto, 'Nenhum') as app_desconto
            FROM veiculo_abastecimentos
            WHERE transacao_id IS NOT NULL
        """)
        for ab in cur.fetchall():
            tid_ab = ab["transacao_id"]
            vp = float(ab["valor_pago"] or 0.0)
            vb = float(ab["valor_bruto"] or vp)
            ec = round(max(0.0, vb - vp), 2) if vb > vp else round(float(ab["desconto"] or 0.0), 2)
            if vb < vp + ec:
                vb = round(vp + ec, 2)
            pct = round((ec / vb) * 100.0, 1) if (vb > 0 and ec > 0) else 0.0
            app_nm = (ab["app_desconto"] or "").strip()
            if not app_nm or app_nm == "Nenhum":
                app_nm = "Posto / Outro"
            if ec > 0:
                abast_map[tid_ab] = f"Economia de {formatar_moeda_br(ec)} ({pct:.1f}%) via {app_nm}"
    except Exception:
        abast_map = {}

    # Dicionários de agrupamento
    grupos_cartao = {}     # chave: (conta, dt_str)
    grupos_pagaleve = {}   # chave: (dt_str, titular_str)
    itens_individuais = []

    for r in rows:
        val = float(r["valor"] or 0.0)
        tipo = r["tipo"] or "despesa"
        if tipo == "receita":
            tot_receitas += val
        elif tipo == "despesa":
            tot_despesas += val

        dt_str = str(r["data_efetiva"] or r["data"])[:10]
        try:
            dt_obj = datetime.datetime.strptime(dt_str, "%Y-%m-%d").date()
            dt_fmt = dt_obj.strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str

        pago_flag = 1 if r["pago"] == 1 else 0
        is_atrasada = (tipo == "despesa" and pago_flag == 0 and dt_str < hoje_str)

        grp_str = str(r["grupo_parcelamento"] or "").strip()
        desc_str = str(r["descricao"] or "").strip()
        conta_str = str(r["conta"] or "Mercado Pago").strip()
        cat_str = str(r["categoria"] or "").strip()
        if not cat_str or cat_str.lower() in ("none", "null"):
            cat_str = "Sem categoria"
        subcat_str = str(r["subcategoria"] or "").strip()

        titular_str = str(r["titular"] or "").strip()
        if not titular_str or titular_str in ("A Confirmar", "None", ""):
            titular_str = "Carlos"

        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower() or "pagaleve" in desc_str.lower())
        is_cc = bool((conta_str in nomes_cartoes or "cartão" in conta_str.lower() or "cartao" in conta_str.lower()) 
                     and not is_pl and cat_str != "Pagamento de fatura" and tipo == "despesa")

        num_parc = r["numero_parcela"]
        tot_parc = r["total_parcelas_compra"]
        if is_pl:
            if not num_parc or not tot_parc:
                m_parc = re.search(r'(\d+)\s*/\s*(\d+)', desc_str)
                if m_parc:
                    num_parc = int(m_parc.group(1))
                    tot_parc = int(m_parc.group(2))
                else:
                    num_parc = 1
                    tot_parc = 4

        item_dict = {
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": desc_str,
            "valor": val,
            "tipo": tipo,
            "categoria": cat_str,
            "subcategoria": subcat_str,
            "conta": conta_str,
            "pago": pago_flag,
            "grupo_parcelamento": r["grupo_parcelamento"],
            "numero_parcela": num_parc,
            "total_parcelas_compra": tot_parc,
            "titular": titular_str,
            "is_pagaleve": is_pl,
            "pagaleve_link": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve",
            "juros": float(r["juros"] or 0.0),
            "desconto": float(r["desconto"] or 0.0),
            "motivo_ajuste": r["motivo_ajuste"] or "",
            "eh_passada": False,
            "is_atrasada": is_atrasada,
            "economia_badge": abast_map.get(r["id"], "")
        }

        if is_cc:
            # Agrupar compras de cartão por fatura do cartão
            chave_cc = (conta_str, dt_str)
            if chave_cc not in grupos_cartao:
                cid_clean = re.sub(r'[^a-zA-Z0-9]', '_', conta_str)
                grupos_cartao[chave_cc] = {
                    "is_grupo": True,
                    "tipo_grupo": "cartao",
                    "grupo_id": f"cartao_{cid_clean}_{dt_str.replace('-', '')}",
                    "nome_cartao": conta_str,
                    "descricao": f"Fatura {conta_str}",
                    "categoria": "Cartão de Crédito",
                    "subcategoria": f"Vencimento {dt_fmt}",
                    "conta": conta_str,
                    "data": dt_str,
                    "data_formatada": dt_fmt,
                    "itens": [],
                    "total": 0.0,
                    "valor_pago": 0.0,
                    "valor_pendente": 0.0,
                    "link_origem": "/cartoes"
                }
            grupos_cartao[chave_cc]["itens"].append(item_dict)
            grupos_cartao[chave_cc]["total"] += val
            if pago_flag == 1:
                grupos_cartao[chave_cc]["valor_pago"] += val
            else:
                grupos_cartao[chave_cc]["valor_pendente"] += val

        elif is_pl:
            # Agrupar parcelas Paga Leve por data de vencimento e titular
            chave_pl = (dt_str, titular_str)
            if chave_pl not in grupos_pagaleve:
                tit_clean = re.sub(r'[^a-zA-Z0-9]', '_', titular_str)
                grupos_pagaleve[chave_pl] = {
                    "is_grupo": True,
                    "tipo_grupo": "pagaleve",
                    "grupo_id": f"pagaleve_{tit_clean}_{dt_str.replace('-', '')}",
                    "titular": titular_str,
                    "descricao": f"Paga Leve • {titular_str}",
                    "categoria": "Parcelamento Paga Leve",
                    "subcategoria": f"Vencimento {dt_fmt}",
                    "conta": "Paga Leve",
                    "data": dt_str,
                    "data_formatada": dt_fmt,
                    "itens": [],
                    "total": 0.0,
                    "valor_pago": 0.0,
                    "valor_pendente": 0.0,
                    "link_origem": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve"
                }
            grupos_pagaleve[chave_pl]["itens"].append(item_dict)
            grupos_pagaleve[chave_pl]["total"] += val
            if pago_flag == 1:
                grupos_pagaleve[chave_pl]["valor_pago"] += val
            else:
                grupos_pagaleve[chave_pl]["valor_pendente"] += val

        else:
            item_dict["is_grupo"] = False
            itens_individuais.append(item_dict)

    # Consolidar grupos de cartão
    lista_grupos = []
    for g in list(grupos_cartao.values()):
        tot_g = round(g["total"], 2)
        pago_g = round(g["valor_pago"], 2)
        pend_g = round(g["valor_pendente"], 2)
        qtd = len(g["itens"])
        g["total"] = tot_g
        g["valor"] = tot_g
        g["valor_pago"] = pago_g
        g["valor_pendente"] = pend_g
        g["qtd_itens"] = qtd
        g["descricao"] = f"Fatura {g['nome_cartao']} ({qtd} compras)" if qtd > 1 else f"Fatura {g['nome_cartao']} (1 compra)"
        if pend_g == 0.0:
            g["situacao"] = "paga"
            g["pago"] = 1
            g["is_atrasada"] = False
        elif pago_g > 0.0 and pend_g > 0.0:
            g["situacao"] = "parcial"
            g["pago"] = 0
            g["is_atrasada"] = (g["data"] < hoje_str)
        else:
            g["situacao"] = "pendente"
            g["pago"] = 0
            g["is_atrasada"] = (g["data"] < hoje_str)

        g["transacao_ids"] = [it["id"] for it in g["itens"]]
        g["transacao_ids_pendentes"] = [it["id"] for it in g["itens"] if it["pago"] == 0]
        g["transacao_ids_pagos"] = [it["id"] for it in g["itens"] if it["pago"] == 1]
        
        # Texto consolidado para busca
        partes_busca = [g["nome_cartao"], "fatura", "cartão", "cartao"]
        for it in g["itens"]:
            partes_busca.extend([it["descricao"], it["categoria"], it["subcategoria"]])
        g["texto_busca"] = " ".join(partes_busca).lower()
        lista_grupos.append(g)

    # Consolidar grupos Paga Leve
    for g in list(grupos_pagaleve.values()):
        tot_g = round(g["total"], 2)
        pago_g = round(g["valor_pago"], 2)
        pend_g = round(g["valor_pendente"], 2)
        qtd = len(g["itens"])
        g["total"] = tot_g
        g["valor"] = tot_g
        g["valor_pago"] = pago_g
        g["valor_pendente"] = pend_g
        g["qtd_itens"] = qtd
        g["descricao"] = f"Paga Leve • {g['titular']} ({qtd} parcelas)" if qtd > 1 else f"Paga Leve • {g['titular']} (1 parcela)"
        if pend_g == 0.0:
            g["situacao"] = "paga"
            g["pago"] = 1
            g["is_atrasada"] = False
        elif pago_g > 0.0 and pend_g > 0.0:
            g["situacao"] = "parcial"
            g["pago"] = 0
            g["is_atrasada"] = (g["data"] < hoje_str)
        else:
            g["situacao"] = "pendente"
            g["pago"] = 0
            g["is_atrasada"] = (g["data"] < hoje_str)

        g["transacao_ids"] = [it["id"] for it in g["itens"]]
        g["transacao_ids_pendentes"] = [it["id"] for it in g["itens"] if it["pago"] == 0]
        g["transacao_ids_pagos"] = [it["id"] for it in g["itens"] if it["pago"] == 1]
        
        # Texto consolidado para busca
        partes_busca = ["pagaleve", "paga leve", g["titular"]]
        for it in g["itens"]:
            partes_busca.extend([it["descricao"], it["categoria"], it["subcategoria"], f"parcela {it['numero_parcela']}/{it['total_parcelas_compra']}"])
        g["texto_busca"] = " ".join(partes_busca).lower()
        lista_grupos.append(g)

    # Mesclar lista de apresentação e ordenar por data decrescente
    transacoes = itens_individuais + lista_grupos
    transacoes.sort(key=lambda x: (x["data"], x.get("id", 0)), reverse=True)

    # Contas atrasadas de meses anteriores: despesas pendentes com vencimento anterior ao mês selecionado
    cur.execute("""
        SELECT id, data, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
        ORDER BY data ASC, id ASC
    """, (inicio_mes,))
    rows_atrasadas = cur.fetchall()

    transacoes_atrasadas = []
    tot_atrasadas = 0.0

    for r in rows_atrasadas:
        val = float(r["valor"] or 0.0)
        tot_atrasadas += val
        dt_str = str(r["data"])[:10]
        try:
            dt_obj = datetime.datetime.strptime(dt_str, "%Y-%m-%d").date()
            dt_fmt = dt_obj.strftime("%d/%m/%Y")
        except Exception:
            dt_fmt = dt_str

        grp_str = str(r["grupo_parcelamento"] or "").strip()
        desc_str = str(r["descricao"] or "").strip()
        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower() or "pagaleve" in desc_str.lower())

        num_parc = r["numero_parcela"]
        tot_parc = r["total_parcelas_compra"]
        if is_pl:
            if not num_parc or not tot_parc:
                m_parc = re.search(r'(\d+)\s*/\s*(\d+)', desc_str)
                if m_parc:
                    num_parc = int(m_parc.group(1))
                    tot_parc = int(m_parc.group(2))
                else:
                    num_parc = 1
                    tot_parc = 4

        titular_str = str(r["titular"] or "").strip()
        if not titular_str or titular_str in ("A Confirmar", "None", ""):
            titular_str = "Carlos"

        cat_str = str(r["categoria"] or "").strip()
        if not cat_str or cat_str.lower() in ("none", "null"):
            cat_str = "Sem categoria"

        transacoes_atrasadas.append({
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": desc_str,
            "valor": val,
            "tipo": "despesa",
            "categoria": cat_str,
            "subcategoria": r["subcategoria"] or "",
            "conta": r["conta"] or "Mercado Pago",
            "pago": 0,
            "grupo_parcelamento": r["grupo_parcelamento"],
            "numero_parcela": num_parc,
            "total_parcelas_compra": tot_parc,
            "titular": titular_str,
            "is_pagaleve": is_pl,
            "pagaleve_link": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve",
            "juros": float(r["juros"] or 0.0),
            "desconto": float(r["desconto"] or 0.0),
            "motivo_ajuste": r["motivo_ajuste"] or "",
            "eh_passada": True,
            "is_atrasada": True
        })

    qtd_atrasadas = len(transacoes_atrasadas)

    conn.close()
    saldo_periodo = tot_receitas - tot_despesas

    return templates.TemplateResponse(
        request=request,
        name="lancamentos.html",
        context={
            "transacoes": transacoes,
            "transacoes_atrasadas": transacoes_atrasadas,
            "qtd_atrasadas": qtd_atrasadas,
            "total_atrasadas": tot_atrasadas,
            "total_receitas": tot_receitas,
            "total_despesas": tot_despesas,
            "saldo_periodo": saldo_periodo,
            "mes": mes,
            "ano": ano,
            "hoje_formatado": hoje.strftime("%d/%m/%Y"),
            "mes_nome": mes_nome,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "eh_mes_atual": eh_mes_atual,
            "opcoes_periodo": opcoes_periodo,
            "filtro_inicial": filtro or "",
            "hoje_str": hoje_str,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "categorias_subcategorias_json": json.dumps(CATEGORIAS_SUBCATEGORIAS, ensure_ascii=False),
            "active_tab": "lancamentos"
        }
    )
'''

# Localizar o bloco antigo no web_app.py
padrao_bloco_antigo = r'@app\.get\("/lancamentos", response_class=HTMLResponse\)[\s\S]+?return templates\.TemplateResponse\([\s\S]+?"active_tab": "lancamentos"[\s\S]+?\)\s*\n\s*\)'

# Vamos verificar se o bloco antigo é encontrado
match = re.search(r'@app\.get\("/lancamentos", response_class=HTMLResponse\)[\s\S]+?active_tab": "lancamentos"\s*\}\s*\)', conteudo)
if match:
    print(f"Bloco antigo localizado! Tamanho: {len(match.group(0))} caracteres.")
    conteudo_novo = conteudo[:match.start()] + novo_bloco_lancamentos + conteudo[match.end():]
    with open("web_app.py", "w", encoding="utf-8") as f:
        f.write(conteudo_novo)
    print("web_app.py atualizado com sucesso!")
else:
    print("ERRO: Bloco antigo não localizado por regex!")

