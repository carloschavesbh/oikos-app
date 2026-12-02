import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cursor = conn.cursor()

print("--- GRUPOS CATEGORIA ---")
cursor.execute("SELECT id, nome, icone, tipo, ordem, ativo FROM grupos_categoria ORDER BY tipo, ordem, nome")
grupos = cursor.fetchall()
for g in grupos:
    print(g)

print("\n--- SUBCATEGORIAS (amostra) ---")
cursor.execute("SELECT s.id, s.grupo_id, g.nome, s.nome, s.icone, s.ativo FROM subcategorias s JOIN grupos_categoria g ON s.grupo_id = g.id ORDER BY g.nome, s.ordem, s.nome")
subs = cursor.fetchall()
print(f"Total de subcategorias: {len(subs)}")
for s in subs[:30]:
    print(s)
