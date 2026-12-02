import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

# 1. Remover registro excedente de WellHub Júnior (id=2670)
cur.execute("SELECT id, descricao, data, valor FROM transacoes WHERE id = 2670")
row_dup = cur.fetchone()
if row_dup:
    print(f"Removendo transacao duplicada: {row_dup}")
    cur.execute("DELETE FROM transacoes WHERE id = 2670")
    print("Transacao 2670 removida com sucesso!")
else:
    print("Transacao 2670 já não existe.")

# 2. Atualizar cor do Cartão Inter Aparecida para o laranja oficial do Inter (#ff7a00)
cur.execute("UPDATE cartoes SET cor = '#ff7a00' WHERE id = 40 OR nome LIKE '%Inter%'")
print(f"Cartão Inter atualizado com cor #ff7a00! Linhas afetadas: {cur.rowcount}")

conn.commit()
conn.close()

