with open("web_app.py", "rb") as f:
    raw = f.read()

# Detecta se usa CRLF
is_crlf = b"\r\n" in raw
content = raw.decode("utf-8").replace("\r\n", "\n")

# 1. Inserir calcular_ciclo_fatura_cartao antes de criar_despesa_cartao
codigo_funcao_ciclo = '''def calcular_ciclo_fatura_cartao(dia_fechamento: int, dia_vencimento: int, data_compra: date, fatura_destino: str = "atual") -> Tuple[int, int, int]:
    """Calcula (ano, mes, dia) de vencimento da fatura com base no ciclo de fechamento.
    Exemplo Inter (fecha dia 1, vence dia 7):
    - Compras de 02/Out a 01/Nov -> Fatura de Novembro (vencimento 07/11).
    - Compras de 02/Nov a 01/Dez -> Fatura de Dezembro (vencimento 07/12).
    - Se fatura_destino == 'proxima', avança +1 mês no ciclo.
    """
    dia_c = data_compra.day
    mes_c = data_compra.month
    ano_c = data_compra.year

    if dia_c > dia_fechamento:
        mes_fech = mes_c + 1
        ano_fech = ano_c + ((mes_fech - 1) // 12)
        mes_fech = ((mes_fech - 1) % 12) + 1
    else:
        mes_fech = mes_c
        ano_fech = ano_c

    if dia_vencimento < dia_fechamento:
        mes_venc = mes_fech + 1
        ano_venc = ano_fech + ((mes_venc - 1) // 12)
        mes_venc = ((mes_venc - 1) % 12) + 1
    else:
        mes_venc = mes_fech
        ano_venc = ano_fech

    if str(fatura_destino).strip().lower() == "proxima":
        mes_venc += 1
        ano_venc += (mes_venc - 1) // 12
        mes_venc = ((mes_venc - 1) % 12) + 1

    max_d = calendar.monthrange(ano_venc, mes_venc)[1]
    dia_final = min(dia_vencimento, max_d)
    return ano_venc, mes_venc, dia_final


'''

target_def = "def criar_despesa_cartao("
assert target_def in content, "def criar_despesa_cartao não encontrado"

content = content.replace(target_def, codigo_funcao_ciclo + target_def, 1)

# 2. Atualizar o corpo de criar_despesa_cartao
old_bloco_datas = '''    deslocamento_inicial = 1 if fatura_dest_str == "proxima" else 0
    ano_base = dt_c.year
    mes_base = dt_c.month + deslocamento_inicial
    ano_base += (mes_base - 1) // 12
    mes_base = ((mes_base - 1) % 12) + 1'''

new_bloco_datas = '''    ano_base, mes_base, dia_base = calcular_ciclo_fatura_cartao(dia_fech, dia_venc, dt_c, fatura_dest_str)'''

assert old_bloco_datas in content, "old_bloco_datas não encontrado"
content = content.replace(old_bloco_datas, new_bloco_datas, 1)

# Atualizar o loop em criar_despesa_cartao
old_loop_parc = '''        dia_p = min(dia_venc, max_d)
        dt_venc = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"
        v_p = val_1 if i == 1 else val_parcela
        j_p = juros_1 if i == 1 else juros_parcela
        d_p = f"{descricao.strip()} ({i:02d}/{parcelas_int:02d})" if parcelas_int > 1 else descricao.strip()

        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento, status_pagamento, juros)
            VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, 'pendente', ?)
        """, (dt_venc, d_p, v_p, categoria.strip(), subcat_str, nome_cartao, cartao_id, titular_cartao, i, parcelas_int, grupo, j_p))'''

new_loop_parc = '''        dia_p = min(dia_base, max_d)
        dt_venc = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"
        v_p = val_1 if i == 1 else val_parcela
        j_p = juros_1 if i == 1 else juros_parcela
        d_p = f"{descricao.strip()} ({i:02d}/{parcelas_int:02d})" if parcelas_int > 1 else descricao.strip()
        ref_ext = f"data_compra:{dt_c.strftime('%Y-%m-%d')}"

        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento, status_pagamento, juros, ref_externa)
            VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, 'pendente', ?, ?)
        """, (dt_venc, d_p, v_p, categoria.strip(), subcat_str, nome_cartao, cartao_id, titular_cartao, i, parcelas_int, grupo, j_p, ref_ext))'''

assert old_loop_parc in content, "old_loop_parc não encontrado"
content = content.replace(old_loop_parc, new_loop_parc, 1)

# 3. Atualizar api_cartoes_compra_editar para receber data_compra e juros
old_editar = '''        nova_cat = str(data.get("categoria") or "Cartão").strip()
        nova_data = str(data.get("data") or data.get("vencimento") or "").strip()[:10]
        novo_titular = str(data.get("titular") or data.get("responsavel") or "Carlos").strip()

        num_p = row["numero_parcela"]
        tot_p = row["total_parcelas_compra"]
        if tot_p and tot_p > 1 and num_p:
            desc_sem_sufixo = limpar_descricao_parcela(nova_desc)
            desc_final = f"{desc_sem_sufixo} - Parcela {num_p}/{tot_p}"
        else:
            desc_final = nova_desc

        if nova_data:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, data = ?, titular = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_data, novo_titular, cid))
        else:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, titular = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, novo_titular, cid))'''

new_editar = '''        nova_cat = str(data.get("categoria") or "Cartão").strip()
        nova_data_venc = str(data.get("data") or data.get("vencimento") or "").strip()[:10]
        nova_data_compra = str(data.get("data_compra") or "").strip()[:10]
        novo_titular = str(data.get("titular") or data.get("responsavel") or "Carlos").strip()

        juros_raw = str(data.get("juros") or "0").strip()
        if "," in juros_raw and "." in juros_raw:
            juros_raw = juros_raw.replace(".", "").replace(",", ".")
        elif "," in juros_raw:
            juros_raw = juros_raw.replace(",", ".")
        novo_juros = float(juros_raw or 0.0)

        num_p = row["numero_parcela"]
        tot_p = row["total_parcelas_compra"]
        if tot_p and tot_p > 1 and num_p:
            desc_sem_sufixo = limpar_descricao_parcela(nova_desc)
            desc_final = f"{desc_sem_sufixo} - Parcela {num_p}/{tot_p}"
        else:
            desc_final = nova_desc

        ref_externa_final = f"data_compra:{nova_data_compra}" if nova_data_compra else None

        if nova_data_venc and ref_externa_final:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, data = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_data_venc, novo_titular, novo_juros, ref_externa_final, cid))
        elif nova_data_venc:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, data = ?, titular = ?, juros = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_data_venc, novo_titular, novo_juros, cid))
        elif ref_externa_final:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, novo_titular, novo_juros, ref_externa_final, cid))
        else:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, titular = ?, juros = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, novo_titular, novo_juros, cid))'''

assert old_editar in content, "old_editar não encontrado"
content = content.replace(old_editar, new_editar, 1)

# 4. Atualizar pagina_cartoes (SELECT e extração de data_compra)
old_sql_inter = '''                SELECT id, data, descricao, valor, categoria, conta, pago,
                       grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros
                FROM transacoes
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND (conta = ? OR conta_id = ? OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')'''

new_sql_inter = '''                SELECT id, data, descricao, valor, categoria, conta, pago,
                       grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros, ref_externa
                FROM transacoes
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND (conta = ? OR conta_id = ? OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')'''

assert old_sql_inter in content, "old_sql_inter não encontrado"
content = content.replace(old_sql_inter, new_sql_inter, 1)

old_sql_outro = '''                SELECT id, data, descricao, valor, categoria, conta, pago,
                       grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros
                FROM transacoes
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND (conta = ? OR conta_id = ?)'''

new_sql_outro = '''                SELECT id, data, descricao, valor, categoria, conta, pago,
                       grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros, ref_externa
                FROM transacoes
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND (conta = ? OR conta_id = ?)'''

assert old_sql_outro in content, "old_sql_outro não encontrado"
content = content.replace(old_sql_outro, new_sql_outro, 1)

old_proc_compras = '''        for it in raw_compras:
            val = float(it["valor"] or 0.0)
            tot_fatura += val
            dt_str = str(it["data"])[:10]
            try:
                dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                dt_fmt = dt_str

            compras.append({
                "id": it["id"],
                "data": dt_str,
                "data_formatada": dt_fmt,
                "descricao": it["descricao"],
                "descricao_limpa": limpar_descricao_parcela(it["descricao"]),
                "valor": val,
                "categoria": it["categoria"] or "Cartão",
                "conta": it["conta"],
                "pago": 1 if it["pago"] == 1 else 0,
                "numero_parcela": it["numero_parcela"],
                "total_parcelas_compra": it["total_parcelas_compra"],
                "titular": it["titular"] or titular_cartao,
                "juros": float(it["juros"] or 0.0)
            })'''

new_proc_compras = '''        for it in raw_compras:
            val = float(it["valor"] or 0.0)
            tot_fatura += val
            dt_venc_str = str(it["data"])[:10]
            try:
                dt_venc_fmt = datetime.datetime.strptime(dt_venc_str, "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                dt_venc_fmt = dt_venc_str

            ref_ext = str(it["ref_externa"] or "")
            dt_compra_str = ""
            if "data_compra:" in ref_ext:
                try:
                    dt_compra_str = ref_ext.split("data_compra:")[1].strip().split()[0][:10]
                except Exception:
                    dt_compra_str = ""
            if not dt_compra_str:
                dt_compra_str = dt_venc_str

            try:
                dt_compra_fmt = datetime.datetime.strptime(dt_compra_str, "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                dt_compra_fmt = dt_compra_str

            compras.append({
                "id": it["id"],
                "data": dt_venc_str,
                "data_vencimento": dt_venc_str,
                "data_vencimento_formatada": dt_venc_fmt,
                "data_compra": dt_compra_str,
                "data_compra_formatada": dt_compra_fmt,
                "data_formatada": dt_compra_fmt,  # Coluna agora exibe data da realização da compra
                "descricao": it["descricao"],
                "descricao_limpa": limpar_descricao_parcela(it["descricao"]),
                "valor": val,
                "categoria": it["categoria"] or "Cartão",
                "conta": it["conta"],
                "pago": 1 if it["pago"] == 1 else 0,
                "numero_parcela": it["numero_parcela"],
                "total_parcelas_compra": it["total_parcelas_compra"],
                "titular": it["titular"] or titular_cartao,
                "juros": float(it["juros"] or 0.0)
            })'''

assert old_proc_compras in content, "old_proc_compras não encontrado"
content = content.replace(old_proc_compras, new_proc_compras, 1)

final_bytes = content.replace("\n", "\r\n").encode("utf-8") if is_crlf else content.encode("utf-8")
with open("web_app.py", "wb") as f:
    f.write(final_bytes)

print("web_app.py atualizado com sucesso (com line-endings preservados)!")
