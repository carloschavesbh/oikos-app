with open('conciliacao_service.py', 'rb') as f:
    raw = f.read()

content = raw.decode('utf-8').replace('\r\n', '\n')

# 1. Patch inicializar_tabelas_conciliacao to add descricao_original column to lote_itens_conciliacao
target_init = """    if "origem" not in colunas_transacoes:
        try:
            cur.execute("ALTER TABLE transacoes ADD COLUMN origem TEXT")
        except Exception:
            pass"""

new_init = """    if "origem" not in colunas_transacoes:
        try:
            cur.execute("ALTER TABLE transacoes ADD COLUMN origem TEXT")
        except Exception:
            pass

    cur.execute("PRAGMA table_info(lote_itens_conciliacao)")
    colunas_itens = [r[1] for r in cur.fetchall()]
    if "descricao_original" not in colunas_itens:
        try:
            cur.execute("ALTER TABLE lote_itens_conciliacao ADD COLUMN descricao_original TEXT")
        except Exception:
            pass"""

assert target_init in content, "target_init não encontrado"
content = content.replace(target_init, new_init, 1)

# 2. Patch sugerir_classificacao_e_matching to support full matched transaction details and candidate list
target_matching = """    # 5. Buscar correspondência em transacoes_db (Matching por Valor e Data Próxima)
    melhor_match = None
    menor_distancia_dias = 999

    try:
        data_item = datetime.strptime(dt, "%Y-%m-%d").date()
    except Exception:
        data_item = None

    for tx in transacoes_db:
        if tx["tipo"] == tipo and abs(tx["valor"] - val) < 0.02:
            dist_dias = 999
            if data_item:
                try:
                    data_tx = datetime.strptime(tx["data"], "%Y-%m-%d").date()
                    dist_dias = abs((data_item - data_tx).days)
                except Exception:
                    pass

            if dist_dias <= 3 and dist_dias < menor_distancia_dias:
                melhor_match = tx
                menor_distancia_dias = dist_dias

    if melhor_match:
        resultado["acao_sugerida"] = "vincular"
        resultado["transacao_id_sugerida"] = melhor_match["id"]
        resultado["categoria_sugerida"] = melhor_match.get("categoria", "Outros")
        resultado["subcategoria_sugerida"] = melhor_match.get("subcategoria", "Geral")
        resultado["tipo_alerta"] = "possivel_duplicata"
        resultado["match_detalhe"] = f"Lançamento existente ID {melhor_match['id']} ({melhor_match['data']} - {melhor_match['descricao']})"
        return resultado"""

new_matching = """    # 5. Buscar correspondência em transacoes_db (Matching por Valor e Data Próxima)
    candidatos_match = []

    try:
        data_item = datetime.strptime(dt, "%Y-%m-%d").date()
    except Exception:
        data_item = None

    for tx in transacoes_db:
        # Match do mesmo tipo financeiro com tolerância de centavos
        if tx["tipo"] == tipo and abs(float(tx["valor"] or 0.0) - val) < 0.05:
            dist_dias = 999
            if data_item:
                try:
                    data_tx = datetime.strptime(str(tx["data"])[:10], "%Y-%m-%d").date()
                    dist_dias = abs((data_item - data_tx).days)
                except Exception:
                    dist_dias = 999

            if dist_dias <= 7:
                candidatos_match.append({
                    "id": tx["id"],
                    "data": str(tx["data"])[:10],
                    "descricao": tx["descricao"],
                    "valor": float(tx["valor"] or 0.0),
                    "tipo": tx["tipo"],
                    "categoria": tx.get("categoria") or "Outros",
                    "subcategoria": tx.get("subcategoria") or "Geral",
                    "conta": tx.get("conta") or "Mercado Pago",
                    "distancia_dias": dist_dias,
                    "pago": tx.get("pago", 0)
                })

    candidatos_match.sort(key=lambda x: (x["distancia_dias"], x["id"]))

    if candidatos_match:
        melhor_match = candidatos_match[0]
        resultado["acao_sugerida"] = "vincular"
        resultado["transacao_id_sugerida"] = melhor_match["id"]
        resultado["categoria_sugerida"] = melhor_match.get("categoria", "Outros")
        resultado["subcategoria_sugerida"] = melhor_match.get("subcategoria", "Geral")
        resultado["tipo_alerta"] = "possivel_duplicata"
        resultado["match_transacao"] = melhor_match
        resultado["match_candidatos"] = candidatos_match
        resultado["match_detalhe"] = f"Lançamento existente ID {melhor_match['id']} ({melhor_match['data']} - {melhor_match['descricao']})"
        return resultado"""

assert target_matching in content, "target_matching não encontrado"
content = content.replace(target_matching, new_matching, 1)

# 3. Patch processar_previa_importacao to include match_transacao, match_candidatos, and descricao_editada
target_previa_item = """        itens_previa.append({
            "linha_num": item["linha_num"],
            "data": item["data"],
            "descricao": item["descricao"],
            "ref_id": item["ref_id"],
            "valor": item["valor"],
            "tipo": item["tipo"],
            "saldo_parcial": item["saldo_parcial"],
            "tipo_alerta": sugestao["tipo_alerta"],
            "acao_sugerida": acao,
            "transacao_id_sugerida": sugestao["transacao_id_sugerida"],
            "match_detalhe": sugestao["match_detalhe"],
            "categoria_sugerida": sugestao["categoria_sugerida"],
            "subcategoria_sugerida": sugestao["subcategoria_sugerida"],
            "motivo_ignorado": sugestao["motivo_ignorado"],
            "linha_bruta": item["linha_bruta"]
        })"""

new_previa_item = """        itens_previa.append({
            "linha_num": item["linha_num"],
            "data": item["data"],
            "descricao": item["descricao"],
            "descricao_editada": item["descricao"],
            "descricao_original": item["descricao"],
            "ref_id": item["ref_id"],
            "valor": item["valor"],
            "tipo": item["tipo"],
            "saldo_parcial": item["saldo_parcial"],
            "tipo_alerta": sugestao["tipo_alerta"],
            "acao_sugerida": acao,
            "transacao_id_sugerida": sugestao["transacao_id_sugerida"],
            "match_detalhe": sugestao["match_detalhe"],
            "match_transacao": sugestao.get("match_transacao"),
            "match_candidatos": sugestao.get("match_candidatos", []),
            "categoria_sugerida": sugestao["categoria_sugerida"],
            "subcategoria_sugerida": sugestao["subcategoria_sugerida"],
            "motivo_ignorado": sugestao["motivo_ignorado"],
            "linha_bruta": item["linha_bruta"]
        })"""

assert target_previa_item in content, "target_previa_item não encontrado"
content = content.replace(target_previa_item, new_previa_item, 1)

# 4. Patch registrar_lote_pendente to store descricao_original
target_reg = """            INSERT INTO lote_itens_conciliacao (
                lote_id, linha_num, data, descricao, valor, tipo, ref_id,
                saldo_parcial, tipo_alerta, acao_sugerida, transacao_id_sugerida,
                status_conciliacao, categoria_sugerida, subcategoria_sugerida,
                motivo_ignorado, linha_bruta
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendente', ?, ?, ?, ?)
        \"\"\", (
            lote_id,
            item["linha_num"],
            item["data"],
            item["descricao"],"""

new_reg = """            INSERT INTO lote_itens_conciliacao (
                lote_id, linha_num, data, descricao, descricao_original, valor, tipo, ref_id,
                saldo_parcial, tipo_alerta, acao_sugerida, transacao_id_sugerida,
                status_conciliacao, categoria_sugerida, subcategoria_sugerida,
                motivo_ignorado, linha_bruta
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendente', ?, ?, ?, ?)
        \"\"\", (
            lote_id,
            item["linha_num"],
            item["data"],
            item.get("descricao_editada") or item["descricao"],
            item.get("descricao_original") or item["descricao"],"""

assert target_reg in content, "target_reg não encontrado"
content = content.replace(target_reg, new_reg, 1)

# 5. Patch aplicar_lote_conciliacao to use edited description
target_aplicar = """        decisao = decisoes_map.get(iid, {
            "acao": acao_sug,
            "transacao_id": tx_sug,
            "categoria": cat_sug,
            "subcategoria": subcat_sug,
            "motivo": ""
        })

        acao = decisao.get("acao", acao_sug)
        tx_id_escolhido = decisao.get("transacao_id", tx_sug)
        cat_escolhida = decisao.get("categoria", cat_sug) or "Outros"
        subcat_escolhida = decisao.get("subcategoria", subcat_sug) or "Geral"
        motivo = decisao.get("motivo", "")

        tx_efetiva = None"""

new_aplicar = """        decisao = decisoes_map.get(iid, {
            "acao": acao_sug,
            "transacao_id": tx_sug,
            "descricao": desc,
            "categoria": cat_sug,
            "subcategoria": subcat_sug,
            "motivo": ""
        })

        acao = decisao.get("acao", acao_sug)
        tx_id_escolhido = decisao.get("transacao_id", tx_sug)
        desc_final = str(decisao.get("descricao") or desc).strip()
        cat_escolhida = decisao.get("categoria", cat_sug) or "Outros"
        subcat_escolhida = decisao.get("subcategoria", subcat_sug) or "Geral"
        motivo = decisao.get("motivo", "")

        tx_efetiva = None"""

assert target_aplicar in content, "target_aplicar não encontrado"
content = content.replace(target_aplicar, new_aplicar, 1)

# Patch novo and transferencia inside aplicar_lote_conciliacao to insert desc_final
target_insert_novo = """        elif acao == "novo":
            # Cria novo lançamento pago/liquidado
            cur.execute(\"\"\"
                INSERT INTO transacoes (
                    data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, afeta_saldo_bancario, status_pagamento,
                    lote_importacao_id, conciliado_com_extrato, ref_externa, origem
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, 'pago', ?, 1, ?, ?)
            \"\"\", (
                dt, dt, desc, val, tp, cat_escolhida, subcat_escolhida,
                conta_nome, conta_id, lote_id, ref_id, f"Extrato {nome_arquivo}"
            ))"""

new_insert_novo = """        elif acao == "novo":
            # Cria novo lançamento pago/liquidado utilizando a descrição editada pelo usuário
            cur.execute(\"\"\"
                INSERT INTO transacoes (
                    data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, afeta_saldo_bancario, status_pagamento,
                    lote_importacao_id, conciliado_com_extrato, ref_externa, origem
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 1, 'pago', ?, 1, ?, ?)
            \"\"\", (
                dt, dt, desc_final, val, tp, cat_escolhida, subcat_escolhida,
                conta_nome, conta_id, lote_id, ref_id, f"Extrato {nome_arquivo}"
            ))"""

assert target_insert_novo in content, "target_insert_novo não encontrado"
content = content.replace(target_insert_novo, new_insert_novo, 1)

target_insert_transf = """        elif acao == "transferencia":
            # Registra transferência interna garantindo que não entre em receita/despesa orçamentária
            cur.execute(\"\"\"
                INSERT INTO transacoes (
                    data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, afeta_saldo_bancario, status_pagamento,
                    lote_importacao_id, conciliado_com_extrato, ref_externa, origem
                ) VALUES (?, ?, ?, ?, 'transferencia', 'Transferência Entre Contas', 'Transferência Interna',
                    ?, ?, 1, 0, 'pago', ?, 1, ?, ?)
            \"\"\", (
                dt, dt, desc, val, conta_nome, conta_id, lote_id, ref_id, f"Extrato {nome_arquivo}"
            ))"""

new_insert_transf = """        elif acao == "transferencia":
            # Registra transferência interna garantindo que não entre em receita/despesa orçamentária
            cur.execute(\"\"\"
                INSERT INTO transacoes (
                    data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, afeta_saldo_bancario, status_pagamento,
                    lote_importacao_id, conciliado_com_extrato, ref_externa, origem
                ) VALUES (?, ?, ?, ?, 'transferencia', 'Transferência Entre Contas', 'Transferência Interna',
                    ?, ?, 1, 0, 'pago', ?, 1, ?, ?)
            \"\"\", (
                dt, dt, desc_final, val, conta_nome, conta_id, lote_id, ref_id, f"Extrato {nome_arquivo}"
            ))"""

assert target_insert_transf in content, "target_insert_transf não encontrado"
content = content.replace(target_insert_transf, new_insert_transf, 1)

# Also update lote_itens_conciliacao with desc_final
target_update_item = """        cur.execute(\"\"\"
            UPDATE lote_itens_conciliacao
            SET acao_efetiva = ?,
                transacao_id_efetiva = ?,
                status_conciliacao = ?,
                motivo_ignorado = ?
            WHERE id = ?
        \"\"\", (acao, tx_efetiva, status_item, motivo, iid))"""

new_update_item = """        cur.execute(\"\"\"
            UPDATE lote_itens_conciliacao
            SET acao_efetiva = ?,
                transacao_id_efetiva = ?,
                status_conciliacao = ?,
                descricao = ?,
                motivo_ignorado = ?
            WHERE id = ?
        \"\"\", (acao, tx_efetiva, status_item, desc_final, motivo, iid))"""

assert target_update_item in content, "target_update_item não encontrado"
content = content.replace(target_update_item, new_update_item, 1)

with open('conciliacao_service.py', 'wb') as f:
    f.write(content.encode('utf-8'))

print("conciliacao_service.py atualizado com sucesso!")

