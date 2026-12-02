import sqlite3

c2 = sqlite3.connect('financas_remodelacao.db')
c2.row_factory = sqlite3.Row
cur2 = c2.cursor()

cur2.execute("SELECT SUBSTR(data, 1, 7) as mes, tipo, COUNT(*), SUM(valor) FROM transacoes GROUP BY mes, tipo ORDER BY mes, tipo")
print("Distribuição em financas_remodelacao.db:")
for r in cur2.fetchall():
    print(f"  Mês {r['mes']} | {r['tipo']:<7} | {r[2]:>4} registros | Total: R$ {r[3]:>10,.2f}")

cur2.execute("SELECT MIN(id), MAX(id), COUNT(*) FROM transacoes")
print("\nIDs em financas_remodelacao.db:", cur2.fetchone())

cur2.execute("SELECT id, data, descricao, valor, tipo, categoria, conta FROM transacoes ORDER BY id ASC LIMIT 15")
print("\nPrimeiros 15 registros de financas_remodelacao.db:")
for r in cur2.fetchall():
    print(f"  ID {r['id']:<4} | {r['data']} | {r['tipo']} | R$ {r['valor']:>8.2f} | {r['descricao']} | {r['categoria']} | {r['conta']}")

c2.close()

