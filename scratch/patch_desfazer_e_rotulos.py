import re

# 1. Atualizar saldo_service.py
with open('saldo_service.py', 'r', encoding='utf-8') as f:
    s = f.read()

s = s.replace('\r\n', '\n')

old_desfazer_saldo = '''    hoje_iso = date.today().isoformat()
    novo_status = 'atrasada' if (data_venc and str(data_venc) < hoje_iso) else 'pendente'

    cur.execute("""
        UPDATE transacoes
        SET pago = 0, status_pagamento = ?, data_liquidacao = NULL, valor_pago = NULL, juros = 0.0, desconto = 0.0
        WHERE id = ?
    """, (novo_status, transacao_id))
    conn.commit()

    return {
        "transacao_id": transacao_id,
        "descricao": desc,
        "valor_estornado": valor_estornado,
        "data_vencimento": str(data_venc),
        "conta_id": cid_debitada,
        "status": novo_status
    }'''

new_desfazer_saldo = '''    hoje_iso = date.today().isoformat()
    # Se for receita, o status ao reverter para nao-pago e 'pendente'; se despesa com data passada, 'atrasada'
    if tipo == 'receita':
        novo_status = 'pendente'
    else:
        novo_status = 'atrasada' if (data_venc and str(data_venc) < hoje_iso) else 'pendente'

    cur.execute("""
        UPDATE transacoes
        SET pago = 0, status_pagamento = ?, data_liquidacao = NULL, valor_pago = NULL, juros = 0.0, desconto = 0.0
        WHERE id = ?
    """, (novo_status, transacao_id))
    conn.commit()

    return {
        "transacao_id": transacao_id,
        "descricao": desc,
        "valor_estornado": valor_estornado,
        "data_vencimento": str(data_venc),
        "conta_id": cid_debitada,
        "status": novo_status,
        "tipo": tipo
    }'''

if old_desfazer_saldo in s:
    s = s.replace(old_desfazer_saldo, new_desfazer_saldo)
    with open('saldo_service.py', 'w', encoding='utf-8') as f:
        f.write(s)
    print('[OK] saldo_service.py atualizado com suporte a tipo em desfazer!')
else:
    print('[AVISO] old_desfazer_saldo nao encontrado em saldo_service.py')


# 2. Atualizar web_app.py na rota api_desfazer_pagamento
with open('web_app.py', 'r', encoding='utf-8') as f:
    w = f.read()

w = w.replace('\r\n', '\n')

old_msg_web = '''        return {
            "sucesso": True,
            "mensagem": f"Pagamento de '{res['descricao']}' revertido com sucesso! O valor de {formatar_moeda_br(res['valor_estornado'])} foi recomposto.",'''

new_msg_web = '''        is_receita = (res.get("tipo") == "receita")
        termo_acao = "Recebimento" if is_receita else "Pagamento"
        efeito_saldo = "deduzido do saldo de caixa" if is_receita else "recomposto no saldo"
        msg_retorno = f"{termo_acao} de '{res['descricao']}' revertido com sucesso! O valor de {formatar_moeda_br(res['valor_estornado'])} foi {efeito_saldo}."

        return {
            "sucesso": True,
            "mensagem": msg_retorno,
            "tipo": res.get("tipo", "despesa"),'''

if old_msg_web in w:
    w = w.replace(old_msg_web, new_msg_web)
    with open('web_app.py', 'w', encoding='utf-8') as f:
        f.write(w)
    print('[OK] web_app.py atualizado com mensagem dinamica por tipo!')
else:
    print('[AVISO] old_msg_web nao encontrado em web_app.py')

