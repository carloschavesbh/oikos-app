# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Nomes de cartoes
cur.execute("SELECT id, nome FROM cartoes")
cartoes_nomes = [r["nome"] for r in cur.fetchall()]

ids_processados = set()
if cartoes_nomes:
    placeholders = ",".join("?" for _ in cartoes_nomes)
    cur.execute(f"SELECT id FROM transacoes WHERE conta IN ({placeholders}) AND (pago = 0 OR pago IS NULL)", cartoes_nomes)
    for r in cur.fetchall():
        ids_processados.add(r["id"])

cur.execute("SELECT id FROM transacoes WHERE grupo_parcelamento LIKE 'pagaleve_%' AND (pago = 0 OR pago IS NULL)")
for r in cur.fetchall():
    ids_processados.add(r["id"])

print("IDs já atribuídos a Cartões ou Paga Leve:", len(ids_processados))

cur.execute("""
    SELECT id, data, descricao, valor, categoria, subcategoria, conta, grupo_parcelamento, numero_parcela, total_parcelas_compra, pago
    FROM transacoes
    WHERE grupo_parcelamento IS NOT NULL AND grupo_parcelamento != '' AND (pago = 0 OR pago IS NULL)
    ORDER BY data ASC
""")
rows = cur.fetchall()

outros_parcelamentos = [r for r in rows if r["id"] not in ids_processados]

print(f"\n--- REGISTROS EM 'OUTROS PARCELAMENTOS' (Total: {len(outros_parcelamentos)}) ---")
total_outros = 0.0
for r in outros_parcelamentos:
    val = float(r["valor"] or 0.0)
    total_outros += val
    print(f"ID {r['id']:4d} | Data: {r['data']} | R$ {val:7.2f} | Grupo: {r['grupo_parcelamento']:20s} | Desc: {r['descricao']}")

print(f"\nSOMA TOTAL DE 'OUTROS PARCELAMENTOS': R$ {total_outros:.2f}")

# Todos os grupos_parcelamento existentes no banco
print("\n--- DISTRIBUIÇÃO DE grupo_parcelamento NO BANCO (PENDENTES E PAGOS) ---")
cur.execute("""
    SELECT grupo_parcelamento, COUNT(*) as qtd, SUM(valor) as total,
           SUM(CASE WHEN pago=1 THEN 1 ELSE 0 END) as pagos,
           SUM(CASE WHEN pago=0 OR pago IS NULL THEN 1 ELSE 0 END) as pendentes
    FROM transacoes
    WHERE grupo_parcelamento IS NOT NULL AND grupo_parcelamento != ''
    GROUP BY grupo_parcelamento
""")
for g in cur.fetchall():
    print(f"Grupo: {g['grupo_parcelamento']:30s} | Qtd: {g['qtd']:2d} (Pagos: {g['pagos']:2d}, Pend: {g['pendentes']:2d}) | Total: R$ {float(g['total'] or 0.0):.2f}")

conn.close()

