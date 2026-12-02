import sys

with open('web_app.py', 'rb') as f:
    data = f.read()

target = """        nova_cat = str(data.get("categoria") or "Cartão").strip()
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
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, data = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, nova_data_venc, novo_titular, novo_juros, ref_externa_final, cid))
        elif nova_data_venc:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, data = ?, titular = ?, juros = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, nova_data_venc, novo_titular, novo_juros, cid))
        elif ref_externa_final:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, novo_titular, novo_juros, ref_externa_final, cid))
        else:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, titular = ?, juros = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, novo_titular, novo_juros, cid))

        conn.commit()"""

replacement = """        nova_cat = str(data.get("categoria") or "Cartão").strip()
        nova_subcat = str(data.get("subcategoria") or "").strip()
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
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, data = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, nova_subcat, nova_data_venc, novo_titular, novo_juros, ref_externa_final, cid))
        elif nova_data_venc:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, data = ?, titular = ?, juros = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, nova_subcat, nova_data_venc, novo_titular, novo_juros, cid))
        elif ref_externa_final:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, nova_subcat, novo_titular, novo_juros, ref_externa_final, cid))
        else:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, titular = ?, juros = ?
                WHERE id = ?
            \"\"\", (desc_final, novo_valor, nova_cat, nova_subcat, novo_titular, novo_juros, cid))

        conn.commit()"""

is_crlf = b'\r\n' in data
nl = '\r\n' if is_crlf else '\n'

target_b = target.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
replacement_b = replacement.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')

if target_b in data:
    data = data.replace(target_b, replacement_b, 1)
    with open('web_app.py', 'wb') as f:
        f.write(data)
    print("SUCCESS: api_cartoes_compra_editar patched!")
else:
    print("ERROR: target_b not found!")

