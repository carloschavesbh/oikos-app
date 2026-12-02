import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("--- TRANSACOES COM grupo_parcelamento ---")
cur.execute('''
    SELECT id, data, descricao, grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, categoria, pago, valor
    FROM transacoes 
    WHERE grupo_parcelamento LIKE "%pagaleve%" 
    LIMIT 15
''')
rows = cur.fetchall()
print(f"Total encontradas: {len(rows)}")
for r in rows:
    print(dict(r))

print("\n--- TRANSACOES COM PAGALEVE NO TEXTO MAS SEM grupo_parcelamento ---")
cur.execute('''
    SELECT id, data, descricao, grupo_parcelamento, titular, categoria, pago, valor
    FROM transacoes 
    WHERE (descricao LIKE "%paga leve%" OR descricao LIKE "%pagaleve%")
      AND (grupo_parcelamento IS NULL OR grupo_parcelamento = "")
    LIMIT 15
''')
rows2 = cur.fetchall()
print(f"Total encontradas sem grupo_parcelamento: {len(rows2)}")
for r in rows2:
    print(dict(r))

conn.close()

