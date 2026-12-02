with open('web_app.py', 'rb') as f:
    data = f.read()

old_b = b"""        SELECT id, data, descricao, valor, categoria, conta, conta_id, titular,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, fixo, observacao
        FROM transacoes"""

# Normaliza crlf se necessário
data_str = data.decode('utf-8')

old_q = """        SELECT id, data, descricao, valor, categoria, conta, conta_id, titular,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, fixo, observacao
        FROM transacoes"""

new_q = """        SELECT id, data, descricao, valor, categoria, conta, conta_id, titular,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, subcategoria
        FROM transacoes"""

old_i = """                cur.execute(\"\"\"
                    INSERT INTO transacoes (
                        data, descricao, valor, categoria, conta, conta_id, tipo,
                        pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
                        titular, fixo, observacao
                    ) VALUES (?, ?, ?, ?, ?, ?, 'despesa', 0, ?, ?, ?, ?, ?, ?)
                \"\"\", (
                    dt_parc, desc_futura, row["valor"], row["categoria"], row["conta"], cid,
                    grupo or f"cartao_{row['id']}", p, tot_p, row["titular"], row["fixo"] or 0,
                    f"Parcela projetada automaticamente ({p}/{tot_p})"
                ))"""

new_i = """                cur.execute(\"\"\"
                    INSERT INTO transacoes (
                        data, descricao, valor, categoria, conta, conta_id, tipo,
                        pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
                        titular, subcategoria
                    ) VALUES (?, ?, ?, ?, ?, ?, 'despesa', 0, ?, ?, ?, ?, ?)
                \"\"\", (
                    dt_parc, desc_futura, row["valor"], row["categoria"], row["conta"], cid,
                    grupo or f"cartao_{row['id']}", p, tot_p, row["titular"], row["subcategoria"]
                ))"""

# Substitui tanto com \r\n quanto com \n
data_str = data_str.replace(old_q.replace('\n', '\r\n'), new_q.replace('\n', '\r\n'))
data_str = data_str.replace(old_q, new_q)

data_str = data_str.replace(old_i.replace('\n', '\r\n'), new_i.replace('\n', '\r\n'))
data_str = data_str.replace(old_i, new_i)

with open('web_app.py', 'wb') as f:
    f.write(data_str.encode('utf-8'))

print("web_app.py corrigido com sucesso!")

