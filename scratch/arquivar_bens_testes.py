import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

# 1. Criar tabelas de preservacao de copia se nao existirem
cur.execute("CREATE TABLE IF NOT EXISTS bens_backup_testes AS SELECT * FROM bens")
cur.execute("CREATE TABLE IF NOT EXISTS bens_avaliacoes_backup_testes AS SELECT * FROM bens_avaliacoes")

# 2. Arquivar os 3 bens criados por testes
cur.execute("""
    UPDATE bens SET status = 'arquivado', updated_at = CURRENT_TIMESTAMP
    WHERE id IN (1, 2, 3)
""")
conn.commit()

# 3. Conferir bens ativos e arquivados
cur.execute("SELECT id, nome, status, is_veiculo_drive FROM bens")
print("Estado da tabela bens:")
for r in cur.fetchall():
    print(" ", r)

cur.execute("SELECT COUNT(*) FROM bens WHERE status = 'ativo'")
print("Bens ativos restantes:", cur.fetchone()[0])

cur.execute("SELECT COUNT(*) FROM bens_backup_testes")
print("Registros preservados em bens_backup_testes:", cur.fetchone()[0])

conn.close()

