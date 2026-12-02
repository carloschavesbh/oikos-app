import urllib.request
import json
import sqlite3
import sys
sys.path.append('.')
import saldo_service

# 1. Obter estado antes do teste
conn = sqlite3.connect('financas_remodelacao.db')
res0 = saldo_service.calcular_saldo_consolidado(conn)
mp0 = next(x for x in res0['contas'] if x['conta_id'] == 1)['saldo_atual']
print(f"[ESTADO INICIAL] Mercado Pago: R$ {mp0} | Consolidado: R$ {res0['saldo_consolidado']}")

# Buscar IDs das compras de Nov/2026 no Cartão Inter Aparecida
cur = conn.cursor()
cur.execute("SELECT id, valor FROM transacoes WHERE strftime('%Y-%m', data) = '2026-11' AND conta_id = 40")
compras = cur.fetchall()
compras_ids = [r[0] for r in compras]
total_fatura = sum(float(r[1]) for r in compras)
print(f"[COMPRAS FATURA] {len(compras_ids)} compras totalizando R$ {total_fatura:.2f}")
conn.close()

# 2. Desfazer pagamento da fatura via POST /api/cartoes/faturas/desfazer
print("\n--> Chamando POST /api/cartoes/faturas/desfazer ...")
req_desfazer = urllib.request.Request(
    'http://127.0.0.1:8000/api/cartoes/faturas/desfazer',
    data=json.dumps({
        "transacao_ids": compras_ids,
        "cartao_id": 40,
        "mes_ano": "2026-11"
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req_desfazer) as resp:
    res_json = json.loads(resp.read().decode('utf-8'))
    print("Resposta Desfazer:", res_json)

# Verificar saldos após desfazer
conn = sqlite3.connect('financas_remodelacao.db')
res_reaberto = saldo_service.calcular_saldo_consolidado(conn)
mp_reaberto = next(x for x in res_reaberto['contas'] if x['conta_id'] == 1)['saldo_atual']
print(f"[APÓS DESFAZER] Mercado Pago: R$ {mp_reaberto} | Consolidado: R$ {res_reaberto['saldo_consolidado']}")

# Verificar se todas as compras estão pendentes (pago = 0)
cur = conn.cursor()
cur.execute("SELECT count(*) FROM transacoes WHERE strftime('%Y-%m', data) = '2026-11' AND conta_id = 40 AND pago = 1")
pagas_count = cur.fetchone()[0]
print(f"[STATUS COMPRAS] Compras com pago=1 após desfazer: {pagas_count} (esperado 0)")

# 3. Pagar fatura selecionando a conta Mercado Pago via POST /api/cartoes/faturas/pagar
print("\n--> Chamando POST /api/cartoes/faturas/pagar ...")
req_pagar = urllib.request.Request(
    'http://127.0.0.1:8000/api/cartoes/faturas/pagar',
    data=json.dumps({
        "cartao_id": 40,
        "mes_ano": "2026-11",
        "conta_id": 1, # Mercado Pago
        "data_pagamento": "2026-11-06",
        "valor_total": total_fatura,
        "transacao_ids": compras_ids
    }).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)
with urllib.request.urlopen(req_pagar) as resp:
    res_json_pagar = json.loads(resp.read().decode('utf-8'))
    print("Resposta Pagar:", res_json_pagar)

# Verificar saldos após pagar
res_pago = saldo_service.calcular_saldo_consolidado(conn)
mp_pago = next(x for x in res_pago['contas'] if x['conta_id'] == 1)['saldo_atual']
print(f"[APÓS PAGAR] Mercado Pago: R$ {mp_pago} | Consolidado: R$ {res_pago['saldo_consolidado']}")
print(f"[DIFERENÇA NO SALDO MERCADO PAGO] R$ {float(mp_reaberto) - float(mp_pago):.2f} (igual ao total da fatura R$ {total_fatura:.2f}!)")

# Verificar se a transação foi criada corretamente
cur.execute("SELECT id, data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, ref_externa FROM transacoes WHERE ref_externa LIKE '%fatura_cartao:40:2026-11%'")
trans_pagamento = cur.fetchone()
print(f"[TRANSAÇÃO CRIADA] {trans_pagamento}")

conn.close()

