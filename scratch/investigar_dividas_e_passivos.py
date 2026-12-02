# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("--- TABELAS EXISTENTES NO BANCO ---")
cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
for r in cur.fetchall():
    print(r["name"])

print("\n--- CONTEÚDO DE dividas_gerenciamento ---")
try:
    cur.execute("SELECT * FROM dividas_gerenciamento")
    rows = cur.fetchall()
    print(f"Total de dívidas cadastradas: {len(rows)}")
    for r in rows:
        print(dict(r))
except Exception as e:
    print("Erro em dividas_gerenciamento:", e)

print("\n--- CONTEÚDO DE cartoes ---")
try:
    cur.execute("SELECT * FROM cartoes")
    for r in cur.fetchall():
        print(dict(r))
except Exception as e:
    print("Erro em cartoes:", e)

print("\n--- TRANSACOES COM CARTÃO (PENDENTES) ---")
cur.execute("""
    SELECT t.id, t.data, t.descricao, t.valor, t.conta, t.categoria, t.pago
    FROM transacoes t
    WHERE t.conta IN (SELECT nome FROM cartoes) AND (t.pago = 0 OR t.pago IS NULL)
""")
rows_card = cur.fetchall()
print(f"Total pendente em cartões: {len(rows_card)}")
for r in rows_card:
    print(dict(r))

print("\n--- BENS ATIVOS E SEUS VÍNCULOS COM DÍVIDAS ---")
cur.execute("""
    SELECT b.id, b.nome, b.tipo, b.valor_atual_estimado, b.divida_id, b.is_veiculo_drive, b.status
    FROM bens b
    WHERE b.status = 'ativo'
""")
for r in cur.fetchall():
    print(dict(r))

conn.close()

