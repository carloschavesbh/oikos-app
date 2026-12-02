import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

print('=== 1. Auditoria em transacoes.conta ===')
c.execute("""
    SELECT id, data, descricao, valor, conta, conta_id 
    FROM transacoes 
    WHERE conta LIKE '%.svg%' OR conta LIKE '%<%' OR conta LIKE '%.png%'
""")
rows = c.fetchall()
print(f'Total de registros corrompidos com .svg em transacoes.conta: {len(rows)}')
for r in rows:
    print('Corrompido:', r)

print('\n=== 2. Auditoria em TODAS as colunas de transacoes ===')
c.execute('PRAGMA table_info(transacoes)')
cols = [r[1] for r in c.fetchall()]
for col in cols:
    try:
        c.execute(f"SELECT COUNT(*) FROM transacoes WHERE {col} LIKE '%.svg%'")
        cnt = c.fetchone()[0]
        if cnt > 0:
            print(f'Coluna transacoes.{col} contem {cnt} ocorrencias com .svg')
            c.execute(f"SELECT id, data, descricao, {col} FROM transacoes WHERE {col} LIKE '%.svg%'")
            for r in c.fetchall():
                print('   ->', r)
    except Exception:
        pass

print('\n=== 3. Auditoria em todas as outras tabelas do banco ===')
c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in c.fetchall()]
for t in tables:
    if t in ('transacoes', 'sqlite_sequence'):
        continue
    c.execute(f'PRAGMA table_info({t})')
    tcols = [r[1] for r in c.fetchall()]
    for col in tcols:
        if col == 'icone':
            continue
        try:
            c.execute(f"SELECT COUNT(*) FROM {t} WHERE CAST({col} AS TEXT) LIKE '%.svg%'")
            cnt = c.fetchone()[0]
            if cnt > 0:
                print(f'Atenção: Tabela {t}.{col} contem {cnt} registros com .svg!')
                c.execute(f"SELECT * FROM {t} WHERE CAST({col} AS TEXT) LIKE '%.svg%'")
                for r in c.fetchall():
                    print('   ->', r)
        except Exception:
            pass

print('\n=== 4. Verificação de contas_config ===')
c.execute("SELECT id, nome, tipo, cor, icone FROM contas_config")
for r in c.fetchall():
    print('Conta:', r)

conn.close()

