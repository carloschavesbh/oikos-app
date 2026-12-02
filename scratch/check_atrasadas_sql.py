import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cur.execute("""
    SELECT COUNT(*) FROM transacoes 
    WHERE data < date('now') 
      AND (pago = 0 OR pago IS NULL) 
      AND tipo = 'despesa'
""")
qtd = cur.fetchone()[0]
print(f"Total de despesas atrasadas reais no SQLite: {qtd}")

cur.execute("""
    SELECT id, data, descricao, valor, conta, pago 
    FROM transacoes 
    WHERE data < date('now') 
      AND (pago = 0 OR pago IS NULL) 
      AND tipo = 'despesa' 
    ORDER BY data ASC 
    LIMIT 10
""")
print("Primeiras 10 atrasadas:")
for r in cur.fetchall():
    print(r)

conn.close()

