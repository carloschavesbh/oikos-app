import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

c.execute("""
    SELECT g.nome, s.id, s.nome, s.icone
    FROM subcategorias s
    JOIN grupos_categoria g ON s.grupo_id = g.id
    WHERE g.tipo = 'receita'
    ORDER BY g.nome, s.nome
""")
for r in c.fetchall():
    print(r)
