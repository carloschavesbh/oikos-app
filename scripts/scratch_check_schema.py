import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
c = conn.cursor()

c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in c.fetchall()]
print("Tabelas:", tables)

if "recorrencias" in tables:
    c.execute("PRAGMA table_info(recorrencias)")
    print("\nColunas recorrencias:", [r[1] for r in c.fetchall()])
    c.execute("SELECT id, descricao, valor, frequencia, dia_vencimento, ativo, data_inicio, data_fim FROM recorrencias")
    for row in c.fetchall():
        print("Recorrencia:", row)
else:
    print("\nTabela 'recorrencias' não existe!")

c.execute("PRAGMA table_info(transacoes)")
print("\nColunas transacoes:", [r[1] for r in c.fetchall()])

c.execute("SELECT id, data, descricao, valor, categoria, situacao, recorrencia_id, grupo_parcelamento FROM transacoes WHERE LOWER(descricao) LIKE '%claro%' ORDER BY data DESC LIMIT 15")
print("\nTransações Claro:")
for row in c.fetchall():
    print(row)

c.execute("SELECT id, data, descricao, valor, categoria, situacao, recorrencia_id, grupo_parcelamento FROM transacoes WHERE recorrencia_id IS NOT NULL LIMIT 10")
print("\nTransações com recorrencia_id:")
for row in c.fetchall():
    print(row)

