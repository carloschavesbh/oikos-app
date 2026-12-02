import sys

def main():
    path = "saldo_service.py"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Ajustar calcular_saldo_conta para usar COALESCE(valor_pago, valor)
    old_calc = """        SELECT id, data, valor, tipo, conta_id, conta_destino_id, afeta_saldo_bancario, conta
        FROM transacoes
        WHERE pago = 1"""

    new_calc = """        SELECT id, data, COALESCE(valor_pago, valor) as valor, tipo, conta_id, conta_destino_id, afeta_saldo_bancario, conta
        FROM transacoes
        WHERE pago = 1"""

    if old_calc not in content:
        print("[ERRO] old_calc não encontrado em saldo_service.py")
        sys.exit(1)

    content = content.replace(old_calc, new_calc, 1)

    # 2. Ajustar validação de excesso em registrar_pagamento para permitir juros/encargos
    old_validacao = """    # Condição 13: Validação de limite do saldo devedor
    if tipo_ajuste_valor == "normal" and val_pago_dec > saldo_devedor_atual:"""

    new_validacao = """    # Condição 13: Validação de limite do saldo devedor (permite excesso se houver declaração de juros/encargos)
    if tipo_ajuste_valor == "normal" and float(valor_encargos or 0.0) == 0.0 and val_pago_dec > saldo_devedor_atual:"""

    if old_validacao not in content:
        print("[ERRO] old_validacao não encontrado em saldo_service.py")
        sys.exit(1)

    content = content.replace(old_validacao, new_validacao, 1)

    # 3. Atualizar UPDATE transacoes em registrar_pagamento para gravar valor_pago, juros, desconto
    old_update = """    if nome_conta_pag:
        cur.execute(\"\"\"
            UPDATE transacoes
            SET pago = ?, status_pagamento = ?, data_liquidacao = ?, conta = ?, conta_id = ?, afeta_saldo_bancario = ?
            WHERE id = ?
        \"\"\", (novo_pago, novo_status, data_pagamento, nome_conta_pag, conta_id, afeta_saldo_bancario, transacao_id))
    else:
        cur.execute(\"\"\"
            UPDATE transacoes
            SET pago = ?, status_pagamento = ?, data_liquidacao = ?, conta_id = ?, afeta_saldo_bancario = ?
            WHERE id = ?
        \"\"\", (novo_pago, novo_status, data_pagamento, conta_id, afeta_saldo_bancario, transacao_id))"""

    new_update = """    if nome_conta_pag:
        cur.execute(\"\"\"
            UPDATE transacoes
            SET pago = ?, status_pagamento = ?, data_liquidacao = ?, conta = ?, conta_id = ?, afeta_saldo_bancario = ?,
                valor_pago = ?, juros = ?, desconto = ?
            WHERE id = ?
        \"\"\", (novo_pago, novo_status, data_pagamento, nome_conta_pag, conta_id, afeta_saldo_bancario, float(val_pago_dec), float(valor_encargos), float(valor_desconto), transacao_id))
    else:
        cur.execute(\"\"\"
            UPDATE transacoes
            SET pago = ?, status_pagamento = ?, data_liquidacao = ?, conta_id = ?, afeta_saldo_bancario = ?,
                valor_pago = ?, juros = ?, desconto = ?
            WHERE id = ?
        \"\"\", (novo_pago, novo_status, data_pagamento, conta_id, afeta_saldo_bancario, float(val_pago_dec), float(valor_encargos), float(valor_desconto), transacao_id))"""

    if old_update not in content:
        print("[ERRO] old_update não encontrado em saldo_service.py")
        sys.exit(1)

    content = content.replace(old_update, new_update, 1)

    # 4. Atualizar desfazer_pagamento_transacao para limpar valor_pago, juros, desconto
    old_desfazer = """    cur.execute(\"\"\"
        UPDATE transacoes
        SET pago = 0, status_pagamento = ?, data_liquidacao = NULL
        WHERE id = ?
    \"\"\", (novo_status, transacao_id))"""

    new_desfazer = """    cur.execute(\"\"\"
        UPDATE transacoes
        SET pago = 0, status_pagamento = ?, data_liquidacao = NULL, valor_pago = NULL, juros = 0.0, desconto = 0.0
        WHERE id = ?
    \"\"\", (novo_status, transacao_id))"""

    if old_desfazer not in content:
        print("[ERRO] old_desfazer não encontrado em saldo_service.py")
        sys.exit(1)

    content = content.replace(old_desfazer, new_desfazer, 1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("[OK] saldo_service.py atualizado com sucesso!")

if __name__ == "__main__":
    main()

