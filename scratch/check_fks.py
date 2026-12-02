import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [t[0] for t in cur.fetchall()]
for t in tables:
    cur.execute(f"PRAGMA foreign_key_list({t})")
    fks = cur.fetchall()
    for fk in fks:
        if fk[2] == 'transacoes':
            print(f'Tabela {t} tem FK apontando para transacoes: {fk}')

print('Fim da verificação de FKs.')
conn.close()

