import sqlite3

c1 = sqlite3.connect('financas_casa_backup_pre_correcao.db')
c1.row_factory = sqlite3.Row
cur1 = c1.cursor()

# Get transactions in 2026-08 from backup pre-correcao
cur1.execute("""
    SELECT id, data, descricao, valor, tipo, categoria, conta, afeta_saldo_bancario
    FROM transacoes
    WHERE data LIKE '2026-08%'
    ORDER BY id ASC
""")
rows = cur1.fetchall()
print(f"Total em 2026-08: {len(rows)}")

# Check ID ranges
ids = [r["id"] for r in rows]
print(f"Min ID: {min(ids)}, Max ID: {max(ids)}")
print(f"IDs <= 126: {[i for i in ids if i <= 126]}")
print(f"Exemplo de IDs > 126:")
for r in rows[:20]:
    print(f"  ID {r['id']:<5} | {r['data']} | {r['tipo']:<7} | R$ {r['valor']:>8.2f} | {r['descricao']} | {r['categoria']}")

c1.close()

