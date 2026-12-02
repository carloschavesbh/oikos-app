# -*- coding: utf-8 -*-
"""
Adiciona as rotas de desfazer pagamento em web_app.py
"""

def main():
    with open('web_app.py', 'r', encoding='utf-8') as f:
        code = f.read()

    bloco_rota = '''
@app.post("/api/pagamento/desfazer/{transacao_id}")
@app.post("/api/contas_pagar/desfazer/{transacao_id}")
@app.post("/api/estorno/{transacao_id}")
async def api_desfazer_pagamento(transacao_id: int, request: Request):
    """
    Reverte o pagamento de uma conta de forma auditável e segura:
    - Retorna a transação para o status 'pendente' (pago = 0)
    - Limpa data_liquidacao
    - Cancela o registro de pagamento em pagamentos_despesas (cancelado = 1)
    - Recompõe o saldo bancário da conta debitada
    - Recalcula e retorna os novos totais e saldos para atualização reativa da UI
    """
    conn = conectar_db()
    try:
        motivo = "Desfazer pagamento solicitado pelo usuário"
        try:
            payload = await request.json()
            if payload.get("motivo"):
                motivo = str(payload["motivo"]).strip()
        except Exception:
            pass

        res = saldo_service.desfazer_pagamento_transacao(conn, transacao_id, motivo=motivo)
        
        # Recalcular saldos e métricas consolidadas após a reversão
        dados = coletar_dados_dashboard()
        contas_atualizadas = [
            {
                "id": c["id"],
                "nome": c["nome"],
                "saldo_atual": c["saldo_atual"],
                "saldo_formatado": formatar_moeda_br(c["saldo_atual"])
            }
            for c in dados["contas"]
        ]

        return {
            "sucesso": True,
            "mensagem": f"Pagamento de '{res['descricao']}' revertido com sucesso! O valor de {formatar_moeda_br(res['valor_estornado'])} foi recomposto.",
            "transacao_id": transacao_id,
            "status": "pendente",
            "valor_estornado": res["valor_estornado"],
            "conta_id": res["conta_id"],
            "novo_saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
            "contas": contas_atualizadas,
            "novos_totais": {
                "despesa_mensal": formatar_moeda_br(dados["despesa_mensal"]),
                "despesas_pagas": formatar_moeda_br(dados["despesas_pagas"]),
                "despesas_pendentes": formatar_moeda_br(dados["despesas_pendentes"]),
                "saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
                "tot_vence_hoje": formatar_moeda_br(dados["tot_vence_hoje"]),
                "qtd_vence_hoje": len(dados["vence_hoje"]),
                "tot_atrasadas": formatar_moeda_br(dados["tot_atrasadas"]),
                "qtd_atrasadas": len(dados["atrasadas"]),
                "tot_prox7": formatar_moeda_br(dados["tot_prox7"]),
                "qtd_prox7": dados["qtd_prox7"],
                "contas": contas_atualizadas
            }
        }
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()
'''

    # Inserir logo antes de if __name__ == "__main__":
    target = 'if __name__ == "__main__":'
    assert target in code, "Target main não encontrado em web_app.py"
    code = code.replace(target, bloco_rota + '\n\n' + target, 1)

    with open('web_app.py', 'w', encoding='utf-8') as f:
        f.write(code)

    print("web_app.py atualizado com rotas de desfazer pagamento!")

if __name__ == '__main__':
    main()

