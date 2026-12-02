import sys
sys.path.insert(0, '.')
import sqlite3

# Configurar stdout para UTF-8 seguro
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("==================================================")
print("1. TABELA CATEGORIAS CADISTRADAS")
print("==================================================")
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%categ%'")
tables_cat = [r[0] for r in cur.fetchall()]
print("Tabelas de categoria:", tables_cat)

for tbl in tables_cat:
    print(f"\n--- Estrutura e dados de {tbl} ---")
    cur.execute(f"PRAGMA table_info({tbl})")
    cols = [r[1] for r in cur.fetchall()]
    print("Colunas:", cols)
    cur.execute(f"SELECT * FROM {tbl}")
    rows = [dict(r) for r in cur.fetchall()]
    print(f"Total registros em {tbl}: {len(rows)}")
    for r in rows:
        print(" ", r)

print("\n==================================================")
print("2. TABELA LIMITES_CATEGORIA")
print("==================================================")
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%limit%'")
tables_lim = [r[0] for r in cur.fetchall()]
print("Tabelas de limite:", tables_lim)

for tbl in tables_lim:
    print(f"\n--- Estrutura e dados de {tbl} ---")
    cur.execute(f"PRAGMA table_info({tbl})")
    cols = [r[1] for r in cur.fetchall()]
    print("Colunas:", cols)
    cur.execute(f"SELECT * FROM {tbl}")
    rows = [dict(r) for r in cur.fetchall()]
    print(f"Total registros em {tbl}: {len(rows)}")
    for r in rows:
        print(" ", r)

print("\n==================================================")
print("3. CATEGORIAS DISTINTAS USADAS EM TRANSACOES")
print("==================================================")
cur.execute("""
    SELECT categoria, tipo, COUNT(*) as qtd, SUM(valor) as total_historico,
           MIN(data) as primeira_data, MAX(data) as ultima_data
    FROM transacoes
    GROUP BY categoria, tipo
    ORDER BY tipo, categoria
""")
trans_cats = [dict(r) for r in cur.fetchall()]
for tc in trans_cats:
    print(f"[{tc['tipo']}] '{tc['categoria']}': {tc['qtd']} lançamentos | Total: R$ {tc['total_historico']:.2f} | De {tc['primeira_data']} a {tc['ultima_data']}")

conn.close()
