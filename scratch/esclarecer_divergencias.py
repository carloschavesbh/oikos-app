import database
from scratch.importar_extrato_mp import CSV_TEXTO
from conciliacao_service import parse_csv_mercado_pago

dados_csv = parse_csv_mercado_pago(CSV_TEXTO)
itens_csv = dados_csv["transacoes"]

conn = database.conectar_db_hibrido()
cur = conn.cursor()

# 1. Buscar transações do Oikos para conta_id = 1 no período 2026-11-27 a 2026-12-08
cur.execute("""
    SELECT id, data, descricao, valor, tipo, pago, status_pagamento, id_externo, origem
    FROM transacoes
    WHERE conta_id = 1 AND data >= '2026-11-27' AND data <= '2026-12-08'
    ORDER BY data ASC, id ASC
""")
oikos_rows = [dict(zip([d[0] for d in cur.description], r)) for r in cur.fetchall()]

oikos_by_ext = {str(r["id_externo"]): r for r in oikos_rows if r.get("id_externo")}
csv_by_ext = {f"mp_{it['ref_id']}": it for it in itens_csv if it.get("ref_id")}

sem_id_no_oikos = [it for it in itens_csv if f"mp_{it['ref_id']}" not in oikos_by_ext]
sem_id_no_extrato = [r for r in oikos_rows if str(r.get("id_externo") or "") not in csv_by_ext]

print("=== 4 ITENS DO EXTRATO SEM id_externo NO OIKOS ===")
for it in sem_id_no_oikos:
    print(f"  CSV: data={it['data']} | val={it['valor']:.2f} | tipo={it['tipo']} | ref={it['ref_id']} | desc={it['descricao'][:60]}")
    # Candidatos no Oikos por (data, valor)
    cands = [r for r in oikos_rows if str(r["data"]) == it["data"] and abs(abs(float(r["valor"])) - it["valor"]) < 0.02]
    for c in cands:
        print(f"    -> Candidato Oikos id={c['id']}: data={c['data']} val={float(c['valor']):.2f} tipo={c['tipo']} pago={c['pago']} origem={c['origem']} ext={c['id_externo']} desc={c['descricao'][:50]}")

print("\n=== 7 REGISTROS DO OIKOS SEM CORRESPONDÊNCIA POR id_externo NO EXTRATO ===")
for r in sem_id_no_extrato:
    print(f"  Oikos id={r['id']}: data={r['data']} | val={float(r['valor']):.2f} | tipo={r['tipo']} | pago={r['pago']} | origem={r['origem']} | ext={r['id_externo']} | desc={r['descricao'][:55]}")

# 2. Movimentos em 2026-12-09 na conta_id = 1
cur.execute("""
    SELECT id, data, descricao, valor, tipo, pago, origem
    FROM transacoes
    WHERE conta_id = 1 AND data >= '2026-12-09'
    ORDER BY data ASC, id ASC
""")
movs_09 = cur.fetchall()
print(f"\n=== MOVIMENTOS >= 2026-12-09 (conta_id=1): {len(movs_09)} ===")
for m in movs_09:
    print(" ", dict(zip([d[0] for d in cur.description], m)))

# 3. IDs externos repetidos em toda a tabela transacoes
cur.execute("""
    SELECT id_externo, COUNT(*)
    FROM transacoes
    WHERE id_externo IS NOT NULL AND id_externo != ''
    GROUP BY id_externo
    HAVING COUNT(*) > 1
""")
dups_ext = cur.fetchall()
print(f"\n=== id_externo REPETIDOS NA TABELA transacoes: {len(dups_ext)} ===")
for d in dups_ext[:10]:
    print(" ", d[0], d[1])

conn.close()
