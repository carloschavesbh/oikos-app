# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

cur.execute("""
    SELECT id, data, descricao, valor, categoria, subcategoria, conta, grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, pago
    FROM transacoes
    WHERE (pago = 0 OR pago IS NULL)
    ORDER BY data ASC, id ASC
""")
rows = cur.fetchall()
print(f"Total de transações pendentes no banco: {len(rows)}")

categorias = {}
grupos = {}
contas = {}

for r in rows:
    cat = r["categoria"] or "Sem categoria"
    grp = r["grupo_parcelamento"] or "Sem grupo"
    c = r["conta"] or "Sem conta"
    categorias[cat] = categorias.get(cat, 0) + 1
    grupos[grp] = grupos.get(grp, 0) + 1
    contas[c] = contas.get(c, 0) + 1

print("\n--- POR CATEGORIA ---")
for k, v in sorted(categorias.items()):
    print(f"  {k:25s}: {v}")

print("\n--- POR CONTA ---")
for k, v in sorted(contas.items()):
    print(f"  {k:25s}: {v}")

print("\n--- POR GRUPO DE PARCELAMENTO ---")
for k, v in sorted(grupos.items()):
    print(f"  {k:35s}: {v}")

print("\n--- LISTA COMPLETA DAS TRANSAÇÕES PENDENTES ---")
for r in rows:
    print(f"ID {r['id']:4d} | {r['data']} | R$ {float(r['valor'] or 0.0):7.2f} | Conta: {r['conta']:20s} | Cat: {r['categoria']:15s} | Grp: {str(r['grupo_parcelamento']):25s} | Desc: {r['descricao']}")

conn.close()

