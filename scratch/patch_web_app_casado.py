with open("web_app.py", "rb") as f:
    raw = f.read()

is_crlf = b"\r\n" in raw
content = raw.decode("utf-8").replace("\r\n", "\n")

# 1. Modificar assinatura e corpo de criar_despesa_cartao
old_criar_def = '''def criar_despesa_cartao(conn: sqlite3.Connection, cartao_id: int, descricao: str, valor_total: float, data_compra: str, categoria: str, subcategoria: Optional[str] = "", responsavel: Optional[str] = None, parcelas: int = 1, fatura_destino: str = "atual", juros: float = 0.0) -> Tuple[bool, str, List[int]]:'''

new_criar_def = '''def criar_despesa_cartao(conn: sqlite3.Connection, cartao_id: int, descricao: str, valor_total: float, data_compra: str, categoria: str, subcategoria: Optional[str] = "", responsavel: Optional[str] = None, parcelas: int = 1, fatura_destino: str = "atual", juros: float = 0.0, creditar_receita: bool = False, conta_destino_id: Optional[int] = None, descricao_receita: Optional[str] = None, categoria_receita: Optional[str] = None) -> Tuple[bool, str, List[int]]:'''

assert old_criar_def in content, "old_criar_def não encontrado"
content = content.replace(old_criar_def, new_criar_def, 1)

# Bloco de finalização de criar_despesa_cartao (adicionar crédito casado)
old_finalizar_criar = '''        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento, status_pagamento, juros, ref_externa)
            VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, 'pendente', ?, ?)
        """, (dt_venc, d_p, v_p, categoria.strip(), subcat_str, nome_cartao, cartao_id, titular_cartao, i, parcelas_int, grupo, j_p, ref_ext))
        ids_gerados.append(cur.lastrowid)

    conn.commit()
    info_juros = f" (com {formatar_moeda_br(juros_total)} de juros/encargos)" if juros_total > 0 else ""
    return True, f"Compra '{descricao.strip()}' de {formatar_moeda_br(valor_fatura_total)}{info_juros} registrada com sucesso no cartão {nome_cartao} ({parcelas_int}x)!", ids_gerados'''

new_finalizar_criar = '''        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento, status_pagamento, juros, ref_externa)
            VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, 'pendente', ?, ?)
        """, (dt_venc, d_p, v_p, categoria.strip(), subcat_str, nome_cartao, cartao_id, titular_cartao, i, parcelas_int, grupo, j_p, ref_ext))
        ids_gerados.append(cur.lastrowid)

    info_credito = ""
    if creditar_receita and conta_destino_id and valor_base > 0:
        cur.execute("SELECT id, nome FROM contas_config WHERE id = ?", (conta_destino_id,))
        row_cta = cur.fetchone()
        if row_cta:
            nome_cta_dest = str(row_cta["nome"])
            desc_rec = (descricao_receita or "").strip() or f"Empréstimo Pix Cartão - {nome_cartao}"
            cat_rec = (categoria_receita or "").strip() or "Empréstimo / Aporte"
            cur.execute("""
                INSERT INTO transacoes (
                    data, descricao, valor, tipo, categoria, conta, conta_id,
                    pago, afeta_saldo_bancario, status_pagamento, titular,
                    ref_externa, motivo_ajuste
                ) VALUES (
                    ?, ?, ?, 'receita', ?, ?, ?,
                    1, 1, 'pago', ?,
                    ?, ?
                )
            """, (
                dt_c.strftime('%Y-%m-%d'),
                desc_rec,
                round(valor_base, 2),
                cat_rec,
                nome_cta_dest,
                conta_destino_id,
                titular_cartao,
                f"operacao_casada_cartao:{cartao_id}",
                f"Crédito casado de despesa do cartão {nome_cartao}"
            ))
            id_rec = cur.lastrowid
            ids_gerados.append(id_rec)
            info_credito = f" e crédito de {formatar_moeda_br(valor_base)} lançado na conta {nome_cta_dest}"

    conn.commit()
    info_juros = f" (com {formatar_moeda_br(juros_total)} de juros/encargos)" if juros_total > 0 else ""
    return True, f"Compra '{descricao.strip()}' de {formatar_moeda_br(valor_fatura_total)}{info_juros} registrada com sucesso no cartão {nome_cartao} ({parcelas_int}x){info_credito}!", ids_gerados'''

assert old_finalizar_criar in content, "old_finalizar_criar não encontrado"
content = content.replace(old_finalizar_criar, new_finalizar_criar, 1)

# 2. Modificar api_criar_compra_cartao para ler total_fatura, creditar_receita, etc.
old_api_compra = '''        fatura_destino = str(data.get("fatura_destino") or "atual").strip().lower()
        juros_raw = data.get("juros") or data.get("encargos") or 0.0
        juros_num = round(converter_valor_monetario(juros_raw), 2)

        ok, msg, ids = criar_despesa_cartao(
            conn=conn,
            cartao_id=cartao_id,
            descricao=descricao,
            valor_total=valor_num,
            data_compra=data_compra,
            categoria=categoria,
            subcategoria=subcategoria,
            responsavel=responsavel,
            parcelas=parcelas,
            fatura_destino=fatura_destino,
            juros=juros_num
        )'''

new_api_compra = '''        fatura_destino = str(data.get("fatura_destino") or "atual").strip().lower()
        
        total_fatura_raw = data.get("total_fatura") or data.get("total") or 0.0
        total_fatura_num = round(converter_valor_monetario(total_fatura_raw), 2)
        juros_raw = data.get("juros") or data.get("encargos") or 0.0
        juros_num = round(converter_valor_monetario(juros_raw), 2)

        if total_fatura_num > valor_num and juros_num <= 0:
            juros_num = round(total_fatura_num - valor_num, 2)
        elif juros_num > 0 and total_fatura_num <= 0:
            total_fatura_num = round(valor_num + juros_num, 2)

        creditar_receita_raw = data.get("creditar_receita")
        creditar_receita = bool(creditar_receita_raw is True or str(creditar_receita_raw).lower() in ("true", "1", "on", "yes"))
        conta_dest_id_raw = data.get("conta_destino_id") or data.get("conta_destino")
        conta_destino_id = int(conta_dest_id_raw) if (conta_dest_id_raw and str(conta_dest_id_raw).isdigit() and int(conta_dest_id_raw) > 0) else None
        descricao_receita = str(data.get("descricao_receita") or "").strip()
        categoria_receita = str(data.get("categoria_receita") or "Empréstimo / Aporte").strip()

        ok, msg, ids = criar_despesa_cartao(
            conn=conn,
            cartao_id=cartao_id,
            descricao=descricao,
            valor_total=valor_num,
            data_compra=data_compra,
            categoria=categoria,
            subcategoria=subcategoria,
            responsavel=responsavel,
            parcelas=parcelas,
            fatura_destino=fatura_destino,
            juros=juros_num,
            creditar_receita=creditar_receita,
            conta_destino_id=conta_destino_id,
            descricao_receita=descricao_receita,
            categoria_receita=categoria_receita
        )'''

assert old_api_compra in content, "old_api_compra não encontrado"
content = content.replace(old_api_compra, new_api_compra, 1)

# 3. Modificar pagina_cartoes para carregar contas_ativas e categorias_receita
old_cats_cartao = '''    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_desp_cartao = [r[0] for r in cur.fetchall() if r[0]]
    if not cats_desp_cartao:
        cats_desp_cartao = list(CATEGORIAS_SUBCATEGORIAS.keys())

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="cartoes.html",
        context={
            "cartoes": cartoes_dados,
            "cartao_ativo": cartao_ativo,
            "mes_atual": f"{mes:02d}",
            "mes_selecionado": mes,
            "ano_selecionado": ano,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "nome_mes_ano": nome_mes_ano,
            "is_fatura_atual": is_fatura_atual,
            "is_fatura_futura": is_fatura_futura,
            "is_fatura_passada": is_fatura_passada,
            "bancos_disponiveis": BANCOS_DISPONIVEIS,
            "categorias_despesa": cats_desp_cartao,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "responsaveis": ["Carlos", "Fernanda", "Pedro", "Família", "Outro"],
            "hoje": date.today().strftime("%Y-%m-%d"),
            "active_tab": "cartoes"
        }
    )'''

new_cats_cartao = '''    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_desp_cartao = [r[0] for r in cur.fetchall() if r[0]]
    if not cats_desp_cartao:
        cats_desp_cartao = list(CATEGORIAS_SUBCATEGORIAS.keys())

    cur.execute("""
        SELECT id, nome, tipo
        FROM contas_config
        WHERE COALESCE(tipo, '') != 'cofrinho'
        ORDER BY id ASC
    """)
    contas_ativas = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'receita' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_rec = [r[0] for r in cur.fetchall() if r[0]]
    if "Empréstimo / Aporte" not in cats_rec:
        cats_rec.insert(0, "Empréstimo / Aporte")

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="cartoes.html",
        context={
            "cartoes": cartoes_dados,
            "cartao_ativo": cartao_ativo,
            "mes_atual": f"{mes:02d}",
            "mes_selecionado": mes,
            "ano_selecionado": ano,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "nome_mes_ano": nome_mes_ano,
            "is_fatura_atual": is_fatura_atual,
            "is_fatura_futura": is_fatura_futura,
            "is_fatura_passada": is_fatura_passada,
            "bancos_disponiveis": BANCOS_DISPONIVEIS,
            "categorias_despesa": cats_desp_cartao,
            "categorias_receita": cats_rec,
            "contas_ativas": contas_ativas,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "responsaveis": ["Carlos", "Fernanda", "Pedro", "Família", "Outro"],
            "hoje": date.today().strftime("%Y-%m-%d"),
            "active_tab": "cartoes"
        }
    )'''

assert old_cats_cartao in content, "old_cats_cartao não encontrado"
content = content.replace(old_cats_cartao, new_cats_cartao, 1)

final_bytes = content.replace("\n", "\r\n").encode("utf-8") if is_crlf else content.encode("utf-8")
with open("web_app.py", "wb") as f:
    f.write(final_bytes)

print("web_app.py atualizado com suporte a crédito casado e cálculo reverso!")

