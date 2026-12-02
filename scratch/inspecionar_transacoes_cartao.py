import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("SELECT id, data, descricao, valor, tipo, conta, conta_id, afeta_saldo_bancario, pago, data_liquidacao, titular FROM transacoes WHERE conta LIKE '%Inter%' OR conta_id = 40")
for r in cur.fetchall():
    print(dict(r))
