import sqlite3
import os

tracked_dbs = [
    'financas_casa.db',
    'financas_casa_backup.db',
    'financas_teste.db'
]

print("=== BANCOS TRACKEADOS NO REPOSITÓRIO ===")
for db in tracked_dbs:
    if os.path.exists(db):
        size = os.path.getsize(db)
        conn = sqlite3.connect(db)
        tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()]
        has_contas_config = 'contas_config' in tables
        count_trans = 0
        if 'transacoes' in tables:
            count_trans = conn.execute('SELECT COUNT(*) FROM transacoes;').fetchone()[0]
        conn.close()
        print(f"{db:25} | Tamanho: {size:8} bytes | Total tabelas: {len(tables):2} | contas_config: {has_contas_config} | transacoes: {count_trans}")
        print(f"  Tabelas: {tables}")
    else:
        print(f"{db:25} | NÃO ENCONTRADO")

# Agora verificar financas_remodelacao.db
print("\n=== BANCO LOCAL DE REMODELAÇÃO (NÃO TRACKEADO NO GIT) ===")
if os.path.exists('financas_remodelacao.db'):
    size = os.path.getsize('financas_remodelacao.db')
    conn = sqlite3.connect('financas_remodelacao.db')
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()]
    count_trans = conn.execute('SELECT COUNT(*) FROM transacoes;').fetchone()[0]
    conn.close()
    print(f"{'financas_remodelacao.db':25} | Tamanho: {size:8} bytes | Total tabelas: {len(tables):2} | transacoes: {count_trans}")

