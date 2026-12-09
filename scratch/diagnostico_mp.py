import database
from scratch.importar_extrato_mp import CSV_TEXTO
from conciliacao_service import parse_csv_mercado_pago

dados_csv = parse_csv_mercado_pago(CSV_TEXTO)
itens_csv = dados_csv["transacoes"]

conn = database.conectar_db_hibrido()
cur = conn.cursor()

# 1. Buscar transações do Oikos para conta_id = 1 no período 2026-11-27 a 2026-12-08
cur.execute("""
    SELECT id, data, descricao, valor, tipo, categoria, pago, status_pagamento, id_externo, origem, afeta_saldo_bancario
    FROM transacoes
    WHERE conta_id = 1 AND data >= '2026-11-27' AND data <= '2026-12-08'
    ORDER BY data ASC, id ASC
""")
oikos_rows = [dict(zip([d[0] for d in cur.description], r)) for r in cur.fetchall()]

# Mapear por id_externo e por (data, valor)
oikos_by_ext = {str(r["id_externo"]): r for r in oikos_rows if r.get("id_externo")}
csv_by_ext = {f"mp_{it['ref_id']}": it for it in itens_csv if it.get("ref_id")}

correspondentes = []
nao_encontrados_oikos = []
for it in itens_csv:
    ext = f"mp_{it['ref_id']}"
    if ext in oikos_by_ext:
        correspondentes.append((it, oikos_by_ext[ext]))
    else:
        nao_encontrados_oikos.append(it)

nao_encontrados_extrato = []
for r in oikos_rows:
    ext = str(r.get("id_externo") or "")
    if ext not in csv_by_ext:
        nao_encontrados_extrato.append(r)

print(f"=== COMPARAÇÃO PERÍODO 2026-11-27 a 2026-12-08 (Neon) ===")
print(f"Total no extrato CSV: {len(itens_csv)}")
print(f"Total no Oikos (conta_id=1): {len(oikos_rows)}")
print(f"Correspondentes exatos por id_externo: {len(correspondentes)}")
print(f"No extrato mas sem id_externo no Oikos: {len(nao_encontrados_oikos)}")
print(f"No Oikos mas sem id_externo no extrato: {len(nao_encontrados_extrato)}")

# 2. Verificar possíveis duplicados (mesma data + mesmo valor absoluto) no Oikos
from collections import defaultdict
grupos = defaultdict(list)
for r in oikos_rows:
    grupos[(str(r["data"]), round(abs(float(r["valor"])), 2))].append(r)
dups = {k: v for k, v in grupos.items() if len(v) > 1}
print(f"Grupos (data, valor) com >1 registro no Oikos: {len(dups)}")
for k, v in list(dups.items())[:10]:
    print(f"  {k}: {[(x['id'], x['descricao'][:35], x['tipo'], x['id_externo'], x['origem']) for x in v]}")

# 3. Verificar transferências 99Pay, Carteira, Cofrinhos no Oikos (conta_id=1, todo histórico pago=1)
cur.execute("""
    SELECT tipo, COUNT(*), COALESCE(SUM(valor), 0)
    FROM transacoes
    WHERE conta_id = 1 AND pago = 1
      AND (
        LOWER(descricao) LIKE '%99%' OR
        LOWER(descricao) LIKE '%cofrinho%' OR
        LOWER(descricao) LIKE '%dinheiro reservado%' OR
        LOWER(descricao) LIKE '%dinheiro retirado%' OR
        LOWER(descricao) LIKE '%carteira%'
      )
    GROUP BY tipo
""")
print("\n=== TRANSFERÊNCIAS / COFRINHOS / 99PAY / CARTEIRA (conta_id=1, pago=1) ===")
for row in cur.fetchall():
    print(f"  tipo={row[0]}: qtd={row[1]}, soma={float(row[2]):.2f}")

conn.close()
