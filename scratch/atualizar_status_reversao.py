import re

with open("saldo_service.py", "r", encoding="utf-8") as f:
    content = f.read()

target = """    cur.execute(\"\"\"
        UPDATE transacoes
        SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL
        WHERE id = ?
    \"\"\", (transacao_id,))
    conn.commit()

    return {
        "transacao_id": transacao_id,
        "descricao": desc,
        "valor_estornado": valor_estornado,
        "data_vencimento": str(data_venc),
        "conta_id": cid_debitada,
        "status": "pendente"
    }"""

replacement = """    hoje_iso = date.today().isoformat()
    novo_status = 'atrasada' if (data_venc and str(data_venc) < hoje_iso) else 'pendente'

    cur.execute(\"\"\"
        UPDATE transacoes
        SET pago = 0, status_pagamento = ?, data_liquidacao = NULL
        WHERE id = ?
    \"\"\", (novo_status, transacao_id))
    conn.commit()

    return {
        "transacao_id": transacao_id,
        "descricao": desc,
        "valor_estornado": valor_estornado,
        "data_vencimento": str(data_venc),
        "conta_id": cid_debitada,
        "status": novo_status
    }"""

# Normaliza \r\n para \n na busca se necessário
if target in content:
    content = content.replace(target, replacement)
    with open("saldo_service.py", "w", encoding="utf-8") as f:
        f.write(content)
    print("Substituição direta realizada!")
else:
    # Tenta com \r\n
    target_crlf = target.replace("\n", "\r\n")
    replacement_crlf = replacement.replace("\n", "\r\n")
    if target_crlf in content:
        content = content.replace(target_crlf, replacement_crlf)
        with open("saldo_service.py", "w", encoding="utf-8") as f:
            f.write(content)
        print("Substituição CRLF realizada!")
    else:
        print("Target não encontrado no arquivo!")

