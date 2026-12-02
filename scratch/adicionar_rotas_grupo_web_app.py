# -*- coding: utf-8 -*-

rotas_grupo = '''

@app.post("/api/grupo/baixar")
async def api_grupo_baixar(request: Request):
    """
    Executa a baixa em lote de todas as obrigações pendentes de um grupo (Cartão ou Paga Leve):
    - Baixa cada transação individualmente respeitando a conta de liquidação
    - Atualiza os saldos bancários e registros oficiais
    - Retorna resumo detalhado para atualização instantânea da UI
    """
    conn = conectar_db()
    try:
        payload = await request.json()
        transacao_ids = payload.get("transacao_ids", [])
        if not transacao_ids:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Nenhum ID de transação informado."})

        cur = conn.cursor()
        hoje_str = date.today().strftime("%Y-%m-%d")
        baixadas = 0
        total_baixado = 0.0

        for tid in transacao_ids:
            cur.execute("SELECT id, pago, valor, conta, descricao FROM transacoes WHERE id = ?", (tid,))
            r = cur.fetchone()
            if r and r["pago"] == 0:
                val = float(r["valor"] or 0.0)
                cta = r["conta"] or "Mercado Pago"
                saldo_service.atualizar_saldo(conn, cta, -val)
                cur.execute("""
                    UPDATE transacoes
                    SET pago = 1, status_pagamento = 'pago', data_liquidacao = ?
                    WHERE id = ?
                """, (hoje_str, tid))
                cur.execute("""
                    INSERT INTO pagamentos_despesas (transacao_id, data_pagamento, valor_pago, conta_origem)
                    VALUES (?, ?, ?, ?)
                """, (tid, hoje_str, val, cta))
                baixadas += 1
                total_baixado += val

        conn.commit()
        return {
            "sucesso": True,
            "mensagem": f"{baixadas} obrigações baixadas com sucesso! Total: {formatar_moeda_br(total_baixado)}",
            "baixadas": baixadas,
            "total_baixado": total_baixado,
            "transacao_ids": transacao_ids
        }
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/grupo/desfazer")
async def api_grupo_desfazer(request: Request):
    """
    Reverte em lote os pagamentos de todas as obrigações quitadas de um grupo:
    - Retorna cada obrigação para pendente
    - Recompõe integralmente os saldos bancários auditados
    """
    conn = conectar_db()
    try:
        payload = await request.json()
        transacao_ids = payload.get("transacao_ids", [])
        motivo = payload.get("motivo", "Desfazer pagamento em lote do grupo")
        if not transacao_ids:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Nenhum ID de transação informado."})

        cur = conn.cursor()
        desfeitas = 0
        total_desfeito = 0.0

        for tid in transacao_ids:
            cur.execute("SELECT id, pago, valor FROM transacoes WHERE id = ?", (tid,))
            r = cur.fetchone()
            if r and r["pago"] == 1:
                saldo_service.desfazer_pagamento_transacao(conn, tid, motivo=motivo)
                desfeitas += 1
                total_desfeito += float(r["valor"] or 0.0)

        return {
            "sucesso": True,
            "mensagem": f"{desfeitas} pagamentos desfeitos com sucesso! Total recomposto: {formatar_moeda_br(total_desfeito)}",
            "desfeitas": desfeitas,
            "total_desfeito": total_desfeito,
            "transacao_ids": transacao_ids
        }
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()
'''

with open("web_app.py", "r", encoding="utf-8") as f:
    conteudo = f.read()

alvo = "    except Exception as e:\n        return JSONResponse(status_code=400, content={\"sucesso\": False, \"erro\": str(e)})\n    finally:\n        conn.close()\n"

# Inserir logo após a primeira ocorrência desse padrão em api_desfazer_pagamento
idx = conteudo.find(alvo)
if idx != -1:
    pos_inserir = idx + len(alvo)
    conteudo_novo = conteudo[:pos_inserir] + rotas_grupo + conteudo[pos_inserir:]
    with open("web_app.py", "w", encoding="utf-8") as f:
        f.write(conteudo_novo)
    print("Rotas de grupo adicionadas com sucesso em web_app.py!")
else:
    print("Alvo não encontrado!")

