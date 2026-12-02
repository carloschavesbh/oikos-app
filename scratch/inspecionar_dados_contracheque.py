import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute('SELECT * FROM transacoes WHERE id = 2739')
r = cur.fetchone()
print('Transação 2739 atual:')
print(dict(r))

print('\nContas cadastradas em contas_config:')
cur.execute('SELECT id, nome, tipo FROM contas_config')
for c in cur.fetchall():
    print(dict(c))

print('\nCategorias relacionadas a Saúde:')
cur.execute("SELECT DISTINCT categoria, subcategoria FROM transacoes WHERE LOWER(categoria) LIKE '%saúde%' OR LOWER(categoria) LIKE '%saude%'")
for cat in cur.fetchall():
    print(dict(cat))

print('\nCategorias relacionadas a Dívidas / Empréstimos:')
cur.execute("SELECT DISTINCT categoria, subcategoria FROM transacoes WHERE LOWER(categoria) LIKE '%dívida%' OR LOWER(categoria) LIKE '%divida%' OR LOWER(categoria) LIKE '%empréstimo%' OR LOWER(categoria) LIKE '%emprestimo%'")
for cat in cur.fetchall():
    print(dict(cat))

print('\nCategorias relacionadas a Investimento:')
cur.execute("SELECT DISTINCT categoria, subcategoria FROM transacoes WHERE LOWER(categoria) LIKE '%invest%'")
for cat in cur.fetchall():
    print(dict(cat))

conn.close()

