import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, nome, icone FROM grupos_categoria ORDER BY ordem, id")
grupos = c.fetchall()
print("GRUPOS:")
for g in grupos:
    gid, gnom, gic = g
    c.execute("SELECT id, nome, icone FROM subcategorias WHERE grupo_id = ? ORDER BY ordem, id", (gid,))
    subs = c.fetchall()
    print(f"  [{gid}] {gnom} ({gic}): {[s[1] for s in subs]}")

