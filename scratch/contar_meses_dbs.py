import sqlite3

def contar(db_nome):
    conn = sqlite3.connect(db_nome)
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM transacoes")
    tot = cur.fetchone()[0]
    cur.execute("SELECT min(data), max(data) FROM transacoes")
    min_d, max_d = cur.fetchone()
    cur.execute("SELECT substr(data, 1, 7) as m, count(*) FROM transacoes GROUP BY m ORDER BY m")
    meses = {r[0]: r[1] for r in cur.fetchall()}
    conn.close()
    return tot, min_d, max_d, meses

for db in ['financas_casa.db', 'financas_remodelacao.db', 'financas_casa_backup_pre_correcao.db', 'financas_casa_backup_item_erros_20261102_072354.db']:
    tot, min_d, max_d, meses = contar(db)
    print(f"=== {db} ===")
    print(f"Total: {tot} ({min_d} até {max_d})")
    print(meses)
    print()

