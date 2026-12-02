import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

# 1. Normalizar categorias duplicadas em transacoes
c.execute("UPDATE transacoes SET categoria = 'Habitação' WHERE categoria = 'HABITAÇÃO'")
print("Updated HABITAÇÃO:", c.rowcount)
c.execute("UPDATE transacoes SET categoria = 'Saúde' WHERE categoria = 'SAÚDE'")
print("Updated SAÚDE:", c.rowcount)
c.execute("UPDATE transacoes SET categoria = 'Transferência' WHERE categoria = 'TRANSFERÊNCIA'")
print("Updated TRANSFERÊNCIA:", c.rowcount)
c.execute("UPDATE transacoes SET categoria = 'Pessoal — Carlos' WHERE categoria = 'PESSOAL - Carlos'")
print("Updated PESSOAL - Carlos:", c.rowcount)

# 2. Restaurar os 9 lançamentos reais de Novembro/2026 para o Cartão Inter Aparecida (conta_id=40)
# Vamos verificar os 9 registros (IDs 2720 a 2728):
c.execute("""
    UPDATE transacoes
    SET conta = 'Cartão Inter Aparecida',
        conta_id = 40,
        afeta_saldo_bancario = 0
    WHERE id BETWEEN 2720 AND 2728
""")
print("Restaurados 2720-2728 para Cartão Inter Aparecida:", c.rowcount)

# Também verificar se o item 2730 da fatura de Outubro/2026 precisa ter conta_id=40
c.execute("UPDATE transacoes SET conta_id = 40 WHERE id = 2730 AND conta = 'Cartão Inter Aparecida'")
print("Ajustado 2730:", c.rowcount)

conn.commit()

# Verificar itens do Cartão Inter Aparecida em Novembro/2026:
c.execute("""
    SELECT id, data, descricao, valor, pago, conta, conta_id, afeta_saldo_bancario, categoria, ref_externa
    FROM transacoes
    WHERE conta_id = 40 AND strftime('%Y-%m', data) = '2026-11'
    ORDER BY id
""")
rows = c.fetchall()
print(f"\nTotal de itens no Cartão Inter Aparecida em 2026-11: {len(rows)}")
tot = 0.0
for r in rows:
    print(r)
    tot += float(r[3] or 0.0)
print(f"Soma total 2026-11: R$ {tot:.2f}")

conn.close()

