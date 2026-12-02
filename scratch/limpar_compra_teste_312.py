import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

# Remove a compra teste 2730 de 312,00 que havia caído erroneamente em Outubro
cur.execute("SELECT id, data, descricao, valor FROM transacoes WHERE id = 2730")
row = cur.fetchone()
if row:
    print("Removendo compra teste obsoleta que caiu em outubro:", row)
    cur.execute("DELETE FROM transacoes WHERE id = 2730")
    conn.commit()
    print("Transação 2730 removida com sucesso!")
else:
    print("Transação 2730 já não existe.")

# Verifica Novembro
cur.execute("""
    SELECT count(*), sum(valor)
    FROM transacoes
    WHERE (conta_id = 40 OR conta LIKE '%Inter%')
      AND data LIKE '2026-11%'
      AND COALESCE(categoria, '') != 'Pagamento de fatura'
      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
""")
cnt, tot = cur.fetchone()
print(f"Total em Novembro: {cnt} compras, R$ {tot:.2f}")

# Verifica Outubro
cur.execute("""
    SELECT count(*), COALESCE(sum(valor), 0)
    FROM transacoes
    WHERE (conta_id = 40 OR conta LIKE '%Inter%')
      AND data LIKE '2026-10%'
      AND COALESCE(categoria, '') != 'Pagamento de fatura'
      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
""")
cnt_out, tot_out = cur.fetchone()
print(f"Total em Outubro: {cnt_out} compras, R$ {tot_out:.2f}")

conn.close()

