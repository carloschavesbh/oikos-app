import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("""
    SELECT g.id, g.nome, g.tipo, COALESCE(g.icone, '📁') as icone, COALESCE(g.cor, '#3b82f6') as cor, g.ordem, g.ativo,
           (SELECT COUNT(*) FROM transacoes t WHERE t.grupo_id = g.id OR t.categoria = g.nome) as total_transacoes
    FROM grupos_categoria g
    ORDER BY g.tipo, g.ordem, g.nome
""")
grupos = [dict(r) for r in cur.fetchall()]
print(f"Total grupos encontrados: {len(grupos)}")
for g in grupos[:5]:
    print(g)

cur.execute("""
    SELECT s.id, s.grupo_id, s.nome, COALESCE(s.icone, '•') as icone, s.ordem, s.ativo,
           (SELECT COUNT(*) FROM transacoes t WHERE t.subcategoria_id = s.id OR t.subcategoria = s.nome) as total_transacoes
    FROM subcategorias s
    ORDER BY s.grupo_id, s.ordem, s.nome
""")
subs = [dict(r) for r in cur.fetchall()]
print(f"Total subcategorias encontradas: {len(subs)}")
for s in subs[:5]:
    print(s)
conn.close()

