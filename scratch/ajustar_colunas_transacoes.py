def ajustar():
    with open('web_app.py', 'r', encoding='utf-8') as f:
        text = f.read()

    old_query = """        SELECT id, data, descricao, valor, categoria, conta, conta_id, titular,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, fixo, observacao
        FROM transacoes"""

    new_query = """        SELECT id, data, descricao, valor, categoria, conta, conta_id, titular,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, subcategoria
        FROM transacoes"""

    if old_query in text:
        text = text.replace(old_query, new_query, 1)
        print("Query SELECT ajustada!")

    old_insert = """                    INSERT INTO transacoes (
                        data, descricao, valor, categoria, conta, conta_id, tipo,
                        pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
                        titular, fixo, observacao
                    ) VALUES (?, ?, ?, ?, ?, ?, 'despesa', 0, ?, ?, ?, ?, ?, ?)
                """, (
                    dt_parc, desc_futura, row["valor"], row["categoria"], row["conta"], cid,
                    grupo or f"cartao_{row['id']}", p, tot_p, row["titular"], row["fixo"] or 0,
                    f"Parcela projetada automaticamente ({p}/{tot_p})"
                )"""

    new_insert = """                    INSERT INTO transacoes (
                        data, descricao, valor, categoria, conta, conta_id, tipo,
                        pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
                        titular, subcategoria
                    ) VALUES (?, ?, ?, ?, ?, ?, 'despesa', 0, ?, ?, ?, ?, ?)
                """, (
                    dt_parc, desc_futura, row["valor"], row["categoria"], row["conta"], cid,
                    grupo or f"cartao_{row['id']}", p, tot_p, row["titular"], row["subcategoria"]
                )"""

    if old_insert in text:
        text = text.replace(old_insert, new_insert, 1)
        print("Query INSERT ajustada!")

    with open('web_app.py', 'w', encoding='utf-8') as f:
        f.write(text)

if __name__ == '__main__':
    ajustar()

