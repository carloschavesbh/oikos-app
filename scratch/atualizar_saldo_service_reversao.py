# -*- coding: utf-8 -*-
"""
Aplica as melhorias no saldo_service.py:
1. COALESCE(data_liquidacao, data) em calcular_saldo_conta
2. Adiciona a função desfazer_pagamento_transacao
"""

def main():
    with open('saldo_service.py', 'r', encoding='utf-8') as f:
        code = f.read()

    # 1. Ajuste em calcular_saldo_conta
    antigo_datas = '''    if data_inicio:
        query += " AND data >= ?"
        params.append(data_inicio)

    if data_referencia:
        query += " AND data <= ?"
        params.append(data_referencia)'''

    novo_datas = '''    if data_inicio:
        query += " AND COALESCE(data_liquidacao, data) >= ?"
        params.append(data_inicio)

    if data_referencia:
        query += " AND COALESCE(data_liquidacao, data) <= ?"
        params.append(data_referencia)'''

    assert antigo_datas in code, "antigo_datas não encontrado"
    code = code.replace(antigo_datas, novo_datas, 1)

    # 2. Adicionar desfazer_pagamento_transacao
    funcao_desfazer = '''
def desfazer_pagamento_transacao(
    conn: sqlite3.Connection,
    transacao_id: int,
    motivo: str = "Desfazer pagamento solicitado pelo usuário"
) -> Dict[str, Any]:
    """
    Reverte/estorna o pagamento de uma despesa ou obrigação de forma auditável e segura:
    - Valida idempotência: se o lançamento já estiver pendente (pago = 0), impede duplicação.
    - Localiza o último pagamento ativo em pagamentos_despesas e estorna-o com cancelado = 1.
    - Atualiza a transação para status 'pendente' (pago = 0) e limpa data_liquidacao.
    - Recompõe o saldo bancário da conta debitada.
    """
    cur = conn.cursor()
    cur.execute("""
        SELECT id, descricao, valor, data, pago, status_pagamento, conta, conta_id, tipo
        FROM transacoes
        WHERE id = ?
    """, (transacao_id,))
    t = cur.fetchone()
    if not t:
        raise ValueError(f"Lançamento #{transacao_id} não encontrado.")

    tid, desc, valor, data_venc, pago, status_pag, conta_nome, conta_id, tipo = t

    if pago != 1:
        raise ValueError(f"O lançamento '{desc}' (#{transacao_id}) já se encontra pendente ou não possui pagamento ativo para desfazer.")

    # Busca o último pagamento não cancelado
    cur.execute("""
        SELECT id, valor_pago, conta_id, data_pagamento
        FROM pagamentos_despesas
        WHERE transacao_id = ? AND (cancelado = 0 OR cancelado IS NULL)
        ORDER BY id DESC
        LIMIT 1
    """, (transacao_id,))
    row_pag = cur.fetchone()

    valor_estornado = float(valor or 0.0)
    cid_debitada = conta_id
    if row_pag:
        pag_id = row_pag[0]
        valor_estornado = float(row_pag[1] or valor or 0.0)
        cid_debitada = row_pag[2] or conta_id
        estornar_pagamento(conn, pag_id, motivo=motivo)
    else:
        # Fallback de auditoria para transações legadas sem pagamentos_despesas
        cur.execute("""
            INSERT INTO pagamentos_despesas
            (transacao_id, data_pagamento, valor_pago, valor_pago_centavos, conta_id, cancelado, cancelado_em, motivo_cancelamento)
            VALUES (?, CURRENT_DATE, ?, ?, ?, 1, CURRENT_TIMESTAMP, ?)
        """, (transacao_id, float(valor_estornado), decimal_to_cents(to_decimal(valor_estornado)), conta_id, motivo))

    cur.execute("""
        UPDATE transacoes
        SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL
        WHERE id = ?
    """, (transacao_id,))
    conn.commit()

    return {
        "transacao_id": transacao_id,
        "descricao": desc,
        "valor_estornado": valor_estornado,
        "data_vencimento": str(data_venc),
        "conta_id": cid_debitada,
        "status": "pendente"
    }
'''

    target_insercao = 'def estornar_pagamento('
    assert target_insercao in code, "target_insercao não encontrado"
    code = code.replace(target_insercao, funcao_desfazer + '\n\n' + target_insercao, 1)

    with open('saldo_service.py', 'w', encoding='utf-8') as f:
        f.write(code)

    print("saldo_service.py atualizado com sucesso!")

if __name__ == '__main__':
    main()

