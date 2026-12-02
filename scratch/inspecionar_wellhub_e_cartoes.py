import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Buscar WellHub
cur.execute("SELECT * FROM transacoes WHERE descricao LIKE '%WellHub%' OR descricao LIKE '%Wellhub%'")
rows = cur.fetchall()
print('WellHub em transacoes:')
for r in rows:
    print(dict(r))

# Listar tabelas
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
print('\nTodas as tabelas:')
print([r[0] for r in cur.fetchall()])

# Listar cartoes
cur.execute("SELECT * FROM cartoes")
print('\nCartões cadastrados:')
for r in cur.fetchall():
    print(dict(r))

