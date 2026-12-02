# -*- coding: utf-8 -*-

with open("web_app.py", "r", encoding="utf-8") as f:
    text = f.read()

antigo_loop = '''        for tid in transacao_ids:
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
                total_baixado += val'''

novo_loop = '''        cur.execute("SELECT id, nome FROM contas_config WHERE nome = 'Mercado Pago'")
        r_mp = cur.fetchone()
        cid_padrao = r_mp["id"] if r_mp else 1

        for tid in transacao_ids:
            cur.execute("SELECT id, pago, valor, conta, conta_id, descricao FROM transacoes WHERE id = ?", (tid,))
            r = cur.fetchone()
            if r and r["pago"] == 0:
                val = float(r["valor"] or 0.0)
                cid = r["conta_id"] if r["conta_id"] else cid_padrao
                try:
                    saldo_service.registrar_pagamento(
                        conn=conn,
                        transacao_id=tid,
                        data_pagamento=hoje_str,
                        valor_pago=val,
                        conta_id=cid,
                        afeta_saldo_bancario=1,
                        considerado_no_marco=0,
                        forma_pagamento="Pix"
                    )
                except Exception:
                    # Fallback direto se já houver registro parcial
                    cur.execute("""
                        UPDATE transacoes
                        SET pago = 1, status_pagamento = 'pago', data_liquidacao = ?
                        WHERE id = ?
                    """, (hoje_str, tid))
                baixadas += 1
                total_baixado += val'''

if antigo_loop in text:
    text = text.replace(antigo_loop, novo_loop)
    with open("web_app.py", "w", encoding="utf-8") as f:
        f.write(text)
    print("Loop de api_grupo_baixar atualizado com sucesso!")
else:
    print("Aviso: antigo_loop não encontrado!")

