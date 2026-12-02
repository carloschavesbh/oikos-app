@app.get("/lancamentos", response_class=HTMLResponse)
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

    cur.execute("""
        SELECT id, COALESCE(data_liquidacao, data) as data_efetiva, data, data_liquidacao, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE (data >= ? AND data <= ?) OR (pago = 1 AND data_liquidacao >= ? AND data_liquidacao <= ?)
        ORDER BY COALESCE(data_liquidacao, data) DESC, id DESC
    """, (inicio_mes, fim_mes, inicio_mes, fim_mes))
    rows = cur.fetchall()

    hoje_str = hoje.strftime("%Y-%m-%d")
    transacoes = []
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

        transacoes.append({
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": desc_str,
            "valor": val,
            "tipo": tipo,
            "categoria": cat_str,
            "subcategoria": r["subcategoria"] or "",
            "conta": r["conta"] or "Mercado Pago",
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
        })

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
