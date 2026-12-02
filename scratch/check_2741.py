import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, data, descricao, valor, pago, conta_id, ref_externa, categoria FROM transacoes WHERE id = 2741")
print("Item 2741:", c.fetchone())

# And what about 2720 to 2728?
c.execute("SELECT id, data, descricao, valor, pago, conta_id FROM transacoes WHERE id BETWEEN 2720 AND 2728")
print("\nItems 2720-2728:")
for r in c.fetchall():
    print(r)

