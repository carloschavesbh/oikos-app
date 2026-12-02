import sqlite3

c1 = sqlite3.connect('financas_casa_backup_pre_correcao.db')
c1.row_factory = sqlite3.Row
cur1 = c1.cursor()

c2 = sqlite3.connect('financas_remodelacao.db')
c2.row_factory = sqlite3.Row
cur2 = c2.cursor()

for mes in ['2026-08', '2026-09', '2026-10']:
    cur1.execute("SELECT count(*) FROM transacoes WHERE data LIKE ?", (f"{mes}%",))
    cnt1 = cur1.fetchone()[0]
    cur2.execute("SELECT count(*) FROM transacoes WHERE data LIKE ?", (f"{mes}%",))
    cnt2 = cur2.fetchone()[0]
    print(f"=== MÊS {mes} ===")
    print(f"  Backup pré-correção: {cnt1} transações")
    print(f"  Remodelação atual:   {cnt2} transações")
    print(f"  Diferença ausente:   {cnt1 - cnt2} transações")

# Let's inspect the types of transactions in backup pré-correção for August
print("\n--- Distribuição por categoria em 2026-08 no backup pré-correção ---")
cur1.execute("""
    SELECT categoria, count(*), sum(valor)
    FROM transacoes
    WHERE data LIKE '2026-08%'
    GROUP BY categoria
    ORDER BY count(*) DESC
""")
for r in cur1.fetchall():
    print(f"  {r[0]:<30} | {r[1]:>3} transações | R$ {r[2]:>10,.2f}")

print("\n--- Distribuição por categoria em 2026-08 na remodelacao atual ---")
cur2.execute("""
    SELECT categoria, count(*), sum(valor)
    FROM transacoes
    WHERE data LIKE '2026-08%'
    GROUP BY categoria
    ORDER BY count(*) DESC
""")
for r in cur2.fetchall():
    print(f"  {r[0]:<30} | {r[1]:>3} transações | R$ {r[2]:>10,.2f}")

c1.close()
c2.close()

