import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

c.execute("DELETE FROM transacoes WHERE id IN (2741, 2742, 2743, 2744)")
print("Deleted 2741-2744:", c.rowcount)

c.execute("UPDATE transacoes SET total_parcelas_compra = 1, numero_parcela = 1 WHERE id = 2736")

# Set the 9 items of Nov/2026 to pago = 1 (Pagas)
c.execute("""
    UPDATE transacoes
    SET pago = 1,
        status_pagamento = 'PAGA',
        data_liquidacao = '2026-11-06',
        conta = 'Cartão Inter Aparecida',
        conta_id = 40,
        afeta_saldo_bancario = 0
    WHERE id BETWEEN 2720 AND 2728
""")
print("Set 2720-2728 to pago=1:", c.rowcount)

conn.commit()

# Verify Nov/2026 items
c.execute("""
    SELECT id, data, descricao, valor, pago, conta, conta_id, categoria, subcategoria, titular
    FROM transacoes
    WHERE conta_id = 40 AND strftime('%Y-%m', data) = '2026-11'
    ORDER BY id
""")
rows = c.fetchall()
print(f"\nTotal Nov/2026 items: {len(rows)}")
tot = 0.0
for r in rows:
    print(r)
    tot += float(r[3] or 0.0)
print(f"Total da fatura Nov/2026: R$ {tot:.2f}")

conn.close()

