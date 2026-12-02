import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, data, descricao, valor, conta, conta_id, pago, afeta_saldo_bancario, ref_externa, categoria FROM transacoes WHERE id BETWEEN 2720 AND 2728")
for r in c.fetchall():
    print(r)

