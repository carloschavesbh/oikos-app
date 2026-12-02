import sqlite3
c = sqlite3.connect("financas_remodelacao.db")
row = c.execute("SELECT id, data, descricao, valor FROM transacoes WHERE descricao = 'Supermercado' AND valor = 45.0 ORDER BY id DESC LIMIT 1").fetchone()
print("Linha teste inserida:", row)
if row:
    c.execute("DELETE FROM transacoes WHERE id = ?", (row[0],))
    c.commit()
    print("Teste limpo com sucesso!")
c.close()

