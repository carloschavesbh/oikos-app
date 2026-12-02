import sys

with open('web_app.py', 'rb') as f:
    data = f.read()

target = """        cur.execute("SELECT id, nome FROM contas_config WHERE nome = 'Mercado Pago'")
        r_mp = cur.fetchone()
        cid_padrao = r_mp["id"] if r_mp else 1

        for idx, tid in enumerate(transacao_ids):"""

replacement = """        cur.execute("SELECT id, nome FROM contas_config WHERE nome = 'Mercado Pago'")
        r_mp = cur.fetchone()
        cid_padrao = r_mp["id"] if r_mp else 1

        cur.execute("SELECT id, nome FROM cartoes")
        cartoes_cadastrados = {r["id"]: r["nome"] for r in cur.fetchall()}
        cartao_detectado_id = None
        cartao_detectado_nome = None

        for idx, tid in enumerate(transacao_ids):"""

target2 = """                baixadas += 1
                total_baixado += val_item_pago

        conn.commit()"""

replacement2 = """                baixadas += 1
                total_baixado += val_item_pago
                if r and (r["conta_id"] in cartoes_cadastrados or r["conta"] in cartoes_cadastrados.values()):
                    cartao_detectado_id = r["conta_id"] if r["conta_id"] in cartoes_cadastrados else [k for k, v in cartoes_cadastrados.items() if v == r["conta"]][0]
                    cartao_detectado_nome = cartoes_cadastrados.get(cartao_detectado_id, r["conta"])

        # Se as despesas liquidadas forem de cartão de crédito, gera o débito consolidado de Pagamento de Fatura na conta pagadora
        if cartao_detectado_nome and total_baixado > 0:
            cid_final = conta_req if conta_req else cid_padrao
            cur.execute("SELECT nome FROM contas_config WHERE id = ?", (cid_final,))
            r_c_nome = cur.fetchone()
            nome_conta_debito = r_c_nome[0] if r_c_nome else 'Mercado Pago'
            mes_ref_fatura = data_pagamento[:7]
            cur.execute(\"\"\"
                INSERT INTO transacoes
                (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, data_liquidacao, ref_externa, juros, desconto)
                VALUES (?, ?, ?, 'despesa', 'Pagamento de fatura', ?, ?, 1, 1, 'PAGA', ?, ?, ?, ?)
            \"\"\", (
                data_pagamento,
                f"Pagamento de fatura {cartao_detectado_nome}",
                round(total_baixado, 2),
                nome_conta_debito,
                cid_final,
                data_pagamento,
                f"fatura_cartao:{cartao_detectado_id}:{mes_ref_fatura}",
                juros_grp,
                desconto_grp
            ))

        conn.commit()"""

is_crlf = b'\r\n' in data
nl = '\r\n' if is_crlf else '\n'

target_b = target.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
replacement_b = replacement.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
target2_b = target2.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
replacement2_b = replacement2.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')

if target_b in data and target2_b in data:
    data = data.replace(target_b, replacement_b, 1)
    data = data.replace(target2_b, replacement2_b, 1)
    with open('web_app.py', 'wb') as f:
        f.write(data)
    print("SUCCESS: api_grupo_baixar patched for credit card invoices!")
else:
    print("ERROR: targets not found in web_app.py!")

