import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT id, descricao, valor, juros, conta, tipo, pago FROM transacoes WHERE id IN (2795, 2796)")
rows = cur.fetchall()
print("Registros gerados pela API:")
for r in rows:
    print(f"ID {r['id']}: desc='{r['descricao']}', valor={r['valor']}, juros={r['juros']}, conta='{r['conta']}', tipo='{r['tipo']}', pago={r['pago']}")

# Limpar registros de teste
cur.execute("DELETE FROM transacoes WHERE id IN (2795, 2796)")
conn.commit()
conn.close()
print("Limpeza dos registros de teste [2795, 2796] realizada com sucesso!")

