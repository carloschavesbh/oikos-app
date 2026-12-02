import sys

with open('web_app.py', 'rb') as f:
    data = f.read()

# Let's inspect api_cartoes_compra_editar in web_app.py:
target_edit = """        nova_cat = str(data.get("categoria") or "Cartão").strip()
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

        ref_externa_final = f"data_compra:{nova_data_compra}" if nova_data_compra else row.get("ref_externa")

        cur.execute(\"\"\"
            UPDATE transacoes
            SET descricao = ?, valor = ?, categoria = ?, data = ?, titular = ?, juros = ?, ref_externa = ?
            WHERE id = ?
        \"\"\", (desc_final, novo_valor, nova_cat, nova_data_venc or row["data"], novo_titular, novo_juros, ref_externa_final, cid))
        conn.commit()"""

repl_edit = """        nova_cat = str(data.get("categoria") or "Cartão").strip()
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

        ref_externa_final = f"data_compra:{nova_data_compra}" if nova_data_compra else row.get("ref_externa")

        cur.execute(\"\"\"
            UPDATE transacoes
            SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, data = ?, titular = ?, juros = ?, ref_externa = ?
            WHERE id = ?
        \"\"\", (desc_final, novo_valor, nova_cat, nova_subcat, nova_data_venc or row["data"], novo_titular, novo_juros, ref_externa_final, cid))
        conn.commit()"""

endpoint_desfazer = """@app.post("/api/cartoes/faturas/desfazer")
async def api_desfazer_fatura_cartao(request: Request):
    \"\"\"Reabre uma fatura de cartão quitada, estornando a liquidação de suas compras.\"\"\"
    conn = conectar_db()
    try:
        data = await request.json()
        transacao_ids = data.get("transacao_ids", [])
        cartao_id = data.get("cartao_id")
        mes_ano = data.get("mes_ano")  # ex: '2026-11'
        
        cur = conn.cursor()
        if transacao_ids:
            placeholders = ",".join("?" * len(transacao_ids))
            cur.execute(f\"\"\"
                UPDATE transacoes
                SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL
                WHERE id IN ({placeholders})
            \"\"\", tuple(transacao_ids))
        elif cartao_id and mes_ano:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND conta_id = ?
            \"\"\", (mes_ano, cartao_id))
            
        # Cancelar pagamentos em pagamentos_despesas se houver
        if transacao_ids:
            placeholders = ",".join("?" * len(transacao_ids))
            cur.execute(f\"\"\"
                UPDATE pagamentos_despesas
                SET cancelado = 1, cancelado_em = datetime('now', 'localtime'), motivo_cancelamento = 'Reabertura de Fatura'
                WHERE transacao_id IN ({placeholders}) AND cancelado = 0
            \"\"\", tuple(transacao_ids))

        # Remover transação de pagamento consolidado de fatura na conta financeira se houver
        if mes_ano:
            cur.execute(\"\"\"
                DELETE FROM transacoes
                WHERE categoria = 'Pagamento de fatura'
                  AND (data LIKE ? OR ref_externa LIKE ?)
            \"\"\", (f"{mes_ano}%", f"%fatura_cartao:{cartao_id}:{mes_ano}%"))

        conn.commit()
        return JSONResponse({"sucesso": True, "mensagem": "Fatura reaberta com sucesso!"})
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


"""

is_crlf = b'\r\n' in data
nl = '\r\n' if is_crlf else '\n'

def patch_block(src_bytes, tgt, rep):
    tgt_b = tgt.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
    rep_b = rep.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
    if tgt_b in src_bytes:
        print("MATCH FOUND FOR BLOCK!")
        return src_bytes.replace(tgt_b, rep_b, 1)
    else:
        print("BLOCK NOT FOUND!")
        return src_bytes

data = patch_block(data, target_edit, repl_edit)

target_anchor = '@app.post("/api/cartoes/compras/editar")'
target_anchor_b = target_anchor.encode('utf-8')
endpoint_desfazer_b = (endpoint_desfazer.replace('\r\n', '\n').replace('\n', nl) + target_anchor).encode('utf-8')

if target_anchor_b in data:
    data = data.replace(target_anchor_b, endpoint_desfazer_b, 1)
    print("MATCH FOUND FOR ENDPOINT DESFAZER!")
else:
    print("TARGET ANCHOR NOT FOUND!")

with open('web_app.py', 'wb') as f:
    f.write(data)

