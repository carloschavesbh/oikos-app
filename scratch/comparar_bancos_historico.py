import sqlite3

c1 = sqlite3.connect('financas_casa_backup_pre_correcao.db')
c1.row_factory = sqlite3.Row
cur1 = c1.cursor()

c2 = sqlite3.connect('financas_remodelacao.db')
c2.row_factory = sqlite3.Row
cur2 = c2.cursor()

# Get all transactions from both
cur1.execute("SELECT id, data, descricao, valor, tipo, categoria, conta, pago FROM transacoes")
rows1 = {r["id"]: dict(r) for r in cur1.fetchall()}

cur2.execute("SELECT id, data, descricao, valor, tipo, categoria, conta, pago FROM transacoes")
rows2 = {r["id"]: dict(r) for r in cur2.fetchall()}

ids1 = set(rows1.keys())
ids2 = set(rows2.keys())

only_in_1 = ids1 - ids2
only_in_2 = ids2 - ids1
common = ids1 & ids2

print(f"Total em financas_casa_backup_pre_correcao: {len(rows1)}")
print(f"Total em financas_remodelacao: {len(rows2)}")
print(f"Apenas no backup_pre_correcao: {len(only_in_1)}")
print(f"Apenas na remodelacao atual: {len(only_in_2)}")
print(f"Em ambos: {len(common)}")

# Let's see what are the records only in backup_pre_correcao
if only_in_1:
    print("\n--- Exemplos dos registros que estão apenas no backup pré-correção ---")
    cur1.execute(f"SELECT data, descricao, valor, tipo, categoria, conta, pago FROM transacoes WHERE id IN ({','.join(map(str, list(only_in_1)[:20]))})")
    for r in cur1.fetchall():
        print(f"  {r['data']} | {r['tipo']} | R$ {r['valor']} | {r['descricao']} | {r['categoria']} | {r['conta']} | Pago:{r['pago']}")

    # Check months and years of only_in_1
    cur1.execute(f"SELECT SUBSTR(data, 1, 7) as mes, COUNT(*), SUM(valor) FROM transacoes WHERE id IN ({','.join(map(str, only_in_1))}) GROUP BY mes ORDER BY mes")
    print("\nDistribuição mensal dos registros ausentes:")
    for r in cur1.fetchall():
        print(f"  Mês {r['mes']}: {r[1]} registros, Total: R$ {r[2]:,.2f}")

    # Check categories of only_in_1
    cur1.execute(f"SELECT categoria, COUNT(*), SUM(valor) FROM transacoes WHERE id IN ({','.join(map(str, only_in_1))}) GROUP BY categoria ORDER BY COUNT(*) DESC LIMIT 15")
    print("\nCategorias dos registros ausentes:")
    for r in cur1.fetchall():
        print(f"  {r['categoria']}: {r[1]} registros, Total: R$ {r[2]:,.2f}")

c1.close()
c2.close()

