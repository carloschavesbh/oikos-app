import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, data, descricao, valor, tipo, conta, conta_id, pago, afeta_saldo_bancario FROM transacoes WHERE descricao LIKE '%fatura%' OR categoria LIKE '%fatura%' ORDER BY data DESC LIMIT 20")
for r in c.fetchall():
    print(r)

