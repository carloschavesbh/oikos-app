import sqlite3

def get_schema(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()
    schema = {}
    for (t,) in tables:
        cols = cur.execute(f"PRAGMA table_info({t});").fetchall()
        schema[t] = [(c[1], c[2]) for c in cols]
    conn.close()
    return schema

db_remote_ref = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_PRE_REMODELACAO_20261101\database\financas_casa_backup_consistente_20261101.db"
db_local = r"financas_remodelacao.db"

s_remote = get_schema(db_remote_ref)
s_local = get_schema(db_local)

print("=== TABELAS EXCLUSIVAS NA VERSAO ATUAL (LOCAL) ===")
for t in s_local:
    if t not in s_remote:
        print(f"+ Tabela nova: {t} -> {s_local[t]}")

print("\n=== TABELAS EXCLUSIVAS NA VERSAO PRE-REMODELACAO ===")
for t in s_remote:
    if t not in s_local:
        print(f"- Tabela removida/antiga: {t}")

print("\n=== DIFERENCAS DE COLUNAS EM TABELAS COMUNS ===")
for t in s_local:
    if t in s_remote:
        cols_remote = {c[0]: c[1] for c in s_remote[t]}
        cols_local = {c[0]: c[1] for c in s_local[t]}
        added = [c for c in cols_local if c not in cols_remote]
        removed = [c for c in cols_remote if c not in cols_local]
        if added or removed:
            print(f"Tabela {t}:")
            if added:
                print(f"  + Colunas novas: {added}")
            if removed:
                print(f"  - Colunas ausentes: {removed}")

