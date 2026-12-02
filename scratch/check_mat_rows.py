import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, data, descricao, valor, total_parcelas_compra, grupo_parcelamento FROM transacoes WHERE descricao LIKE '%Empréstimo Cartão%'")
for r in c.fetchall():
    print(r)

