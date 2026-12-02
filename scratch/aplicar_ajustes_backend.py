# -*- coding: utf-8 -*-
import re

with open("web_app.py", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Atualizar SELECT em pagina_lancamentos (rows do mês)
alvo1 = """    cur.execute(\"\"\"
        SELECT id, COALESCE(data_liquidacao, data) as data_efetiva, data, data_liquidacao, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE (data >= ? AND data <= ?) OR (pago = 1 AND data_liquidacao >= ? AND data_liquidacao <= ?)
        ORDER BY COALESCE(data_liquidacao, data) DESC, id DESC
    \"\"\", (inicio_mes, fim_mes, inicio_mes, fim_mes))"""

subst1 = """    cur.execute(\"\"\"
        SELECT id, COALESCE(data_liquidacao, data) as data_efetiva, data, data_liquidacao, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE (data >= ? AND data <= ?) OR (pago = 1 AND data_liquidacao >= ? AND data_liquidacao <= ?)
        ORDER BY COALESCE(data_liquidacao, data) DESC, id DESC
    \"\"\", (inicio_mes, fim_mes, inicio_mes, fim_mes))"""

assert alvo1 in content, "Alvo 1 não encontrado!"
content = content.replace(alvo1, subst1, 1)

# 2. Atualizar o loop de transacoes do mês
alvo2 = """        pago_flag = 1 if r["pago"] == 1 else 0
        is_atrasada = (tipo == "despesa" and pago_flag == 0 and dt_str < hoje_str)

        transacoes.append({
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": r["descricao"] or "",
            "valor": val,
            "tipo": tipo,
            "categoria": r["categoria"] or "Geral",
            "subcategoria": r["subcategoria"] or "",
            "conta": r["conta"] or "Mercado Pago",
            "pago": pago_flag,
            "grupo_parcelamento": r["grupo_parcelamento"],
            "numero_parcela": r["numero_parcela"],
            "total_parcelas_compra": r["total_parcelas_compra"],
            "juros": float(r["juros"] or 0.0),
            "desconto": float(r["desconto"] or 0.0),
            "motivo_ajuste": r["motivo_ajuste"] or "",
            "eh_passada": False,
            "is_atrasada": is_atrasada,
            "economia_badge": abast_map.get(r["id"], "")
        })"""

subst2 = """        pago_flag = 1 if r["pago"] == 1 else 0
        is_atrasada = (tipo == "despesa" and pago_flag == 0 and dt_str < hoje_str)

        grp_str = str(r["grupo_parcelamento"] or "").strip()
        desc_str = str(r["descricao"] or "").strip()
        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower() or "pagaleve" in desc_str.lower())

        num_parc = r["numero_parcela"]
        tot_parc = r["total_parcelas_compra"]
        if is_pl:
            if not num_parc or not tot_parc:
                m_parc = re.search(r'(\\d+)\\s*/\\s*(\\d+)', desc_str)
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
        })"""

assert alvo2 in content, "Alvo 2 não encontrado!"
content = content.replace(alvo2, subst2, 1)

# 3. Atualizar SELECT em pagina_lancamentos (rows atrasadas)
alvo3 = """    cur.execute(\"\"\"
        SELECT id, data, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
        ORDER BY data ASC, id ASC
    \"\"\", (inicio_mes,))"""

subst3 = """    cur.execute(\"\"\"
        SELECT id, data, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
        ORDER BY data ASC, id ASC
    \"\"\", (inicio_mes,))"""

assert alvo3 in content, "Alvo 3 não encontrado!"
content = content.replace(alvo3, subst3, 1)

# 4. Atualizar o loop de transacoes_atrasadas
alvo4 = """        transacoes_atrasadas.append({
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": r["descricao"] or "",
            "valor": val,
            "tipo": "despesa",
            "categoria": r["categoria"] or "Geral",
            "subcategoria": r["subcategoria"] or "",
            "conta": r["conta"] or "Mercado Pago",
            "pago": 0,
            "grupo_parcelamento": r["grupo_parcelamento"],
            "numero_parcela": r["numero_parcela"],
            "total_parcelas_compra": r["total_parcelas_compra"],
            "juros": float(r["juros"] or 0.0),
            "desconto": float(r["desconto"] or 0.0),
            "motivo_ajuste": r["motivo_ajuste"] or "",
            "eh_passada": True,
            "is_atrasada": True
        })"""

subst4 = """        grp_str = str(r["grupo_parcelamento"] or "").strip()
        desc_str = str(r["descricao"] or "").strip()
        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower() or "pagaleve" in desc_str.lower())

        num_parc = r["numero_parcela"]
        tot_parc = r["total_parcelas_compra"]
        if is_pl:
            if not num_parc or not tot_parc:
                m_parc = re.search(r'(\\d+)\\s*/\\s*(\\d+)', desc_str)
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
        })"""

assert alvo4 in content, "Alvo 4 não encontrado!"
content = content.replace(alvo4, subst4, 1)

# 5. Em pagina_pagaleve: categoria padrão "Sem categoria" se vazia
alvo5 = """            "categoria": itens_sorted[0].get("categoria") or "Moradia/Contas","""
subst5 = """            "categoria": itens_sorted[0].get("categoria") or "Sem categoria","""
assert alvo5 in content, "Alvo 5 não encontrado!"
content = content.replace(alvo5, subst5, 1)

# 6. Em pagina_pagaleve: passar categorias_subcategorias no context
alvo6 = """            "hoje_iso": hoje_iso,
            "active_tab": "pagaleve"
        }
    )"""

subst6 = """            "hoje_iso": hoje_iso,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "categorias_subcategorias_json": json.dumps(CATEGORIAS_SUBCATEGORIAS, ensure_ascii=False),
            "active_tab": "pagaleve"
        }
    )"""

assert alvo6 in content, "Alvo 6 não encontrado!"
content = content.replace(alvo6, subst6, 1)

# 7. Em api_pagaleve_nova_compra: categoria não chuta Moradia/Contas
alvo7 = """        categoria = str(data.get("categoria") or "Moradia/Contas").strip() or "Moradia/Contas"
        subcategoria = str(data.get("subcategoria") or "PagaLeve").strip() or "PagaLeve\""""

subst7 = """        categoria_raw = str(data.get("categoria") or "").strip()
        if not categoria_raw or categoria_raw.lower() in ("sem categoria", "none"):
            categoria = "Sem categoria"
        else:
            categoria = categoria_raw
        subcategoria = str(data.get("subcategoria") or "PagaLeve").strip() or "PagaLeve\""""

assert alvo7 in content, "Alvo 7 não encontrado!"
content = content.replace(alvo7, subst7, 1)

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Ajustes em web_app.py aplicados com sucesso!")

