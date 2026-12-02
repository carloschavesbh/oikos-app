import shutil
import datetime
import sqlite3

ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup_name = f'financas_remodelacao_backup_pre_exclusao_wellhub_{ts}.db'
shutil.copy2('financas_remodelacao.db', backup_name)
print(f'Backup criado com sucesso: {backup_name}')

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

print('--- BUSCA EM TRANSACOES ---')
cur.execute("""
    SELECT id, data, descricao, valor, tipo, categoria, conta, pago, ref_externa, grupo_parcelamento 
    FROM transacoes 
    WHERE LOWER(descricao) LIKE '%wellhub%'
""")
rows = cur.fetchall()
for r in rows:
    print(r)

print('--- TABELAS QUE MENCIONAM WELLHUB ---')
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [t[0] for t in cur.fetchall()]
for t in tables:
    if t == 'transacoes': continue
    try:
        cur.execute(f"PRAGMA table_info({t})")
        cols = [c[1] for c in cur.fetchall()]
        text_cols = [c for c in cols if 'desc' in c or 'nome' in c or 'obs' in c or 'item' in c]
        for c in text_cols:
            cur.execute(f"SELECT * FROM {t} WHERE LOWER({c}) LIKE '%wellhub%'")
            matches = cur.fetchall()
            if matches:
                print(f'Match na tabela {t}, coluna {c}: {matches}')
    except Exception as e:
        pass

conn.close()

