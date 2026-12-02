import sqlite3
c = sqlite3.connect("financas_remodelacao.db")
rows = c.execute("SELECT id, data, descricao, valor, pago, grupo_parcelamento, status_pagamento FROM transacoes WHERE valor BETWEEN 26.50 AND 26.60").fetchall()
print("Linhas 26.50-26.60:", rows)
pl_compras = c.execute("SELECT id, grupo_parcelamento, descricao, valor_parcela, status FROM pagaleve_compras").fetchall()
print("Paga Leve compras:", pl_compras)
c.close()

