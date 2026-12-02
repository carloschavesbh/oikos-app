import sys
sys.path.append('.')
import sqlite3
import saldo_service

# Testa a lógica de desfazer e pagar fatura diretamente na base
conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cartao_id = 40
mes_ano = '2026-11'
conta_origem_id = 1 # Mercado Pago
nome_cartao = 'Cartão Inter Aparecida'

print("--- Teste de Integridade Pré-Ajustes ---")
# 1. Verificar saldo antes
res_0 = saldo_service.calcular_saldo_consolidado(conn)
mp_0 = next(x for x in res_0['contas'] if x['conta_id'] == conta_origem_id)['saldo_atual']
print(f"Saldo MP inicial: R$ {mp_0} | Consolidado: R$ {res_0['saldo_consolidado']}")

# 2. Desfazer fatura de Nov/2026 se estiver paga
# Buscar compras
cur.execute("""
    SELECT id, valor FROM transacoes
    WHERE strftime('%Y-%m', data) = ? AND conta_id = ?
""", (mes_ano, cartao_id))
compras = cur.fetchall()
compras_ids = [r[0] for r in compras]
tot_fatura = sum(r[1] for r in compras)
print(f"Compras encontradas: {len(compras_ids)}, total fatura: R$ {tot_fatura:.2f}")

# Reabrir compras
placeholders = ",".join("?" * len(compras_ids))
cur.execute(f"""
    UPDATE transacoes
    SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL, afeta_saldo_bancario = 0
    WHERE id IN ({placeholders})
""", tuple(compras_ids))

# Remover qualquer pagamento de fatura anterior
cur.execute("""
    DELETE FROM transacoes
    WHERE (ref_externa LIKE ? OR (LOWER(categoria) = 'pagamento de fatura' AND strftime('%Y-%m', data) = ? AND descricao LIKE ?))
""", (f"%fatura_cartao:{cartao_id}:{mes_ano}%", mes_ano, f"%{nome_cartao}%"))

conn.commit()

res_reaberto = saldo_service.calcular_saldo_consolidado(conn)
mp_reaberto = next(x for x in res_reaberto['contas'] if x['conta_id'] == conta_origem_id)['saldo_atual']
print(f"Após Desfazer - Saldo MP: R$ {mp_reaberto} | Consolidado: R$ {res_reaberto['saldo_consolidado']}")

# 3. Agora Pagar fatura integral via Mercado Pago
data_pagamento = '2026-11-06'
# Marcar compras como pagas
cur.execute(f"""
    UPDATE transacoes
    SET pago = 1, status_pagamento = 'PAGA', data_liquidacao = ?, valor_pago = valor, afeta_saldo_bancario = 0
    WHERE id IN ({placeholders})
""", (data_pagamento, *compras_ids))

# Inserir transação de débito no Mercado Pago
cur.execute("""
    INSERT INTO transacoes
    (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, data_liquidacao, ref_externa)
    VALUES (?, ?, ?, 'despesa', 'Pagamento de fatura', 'Mercado Pago', ?, 1, 1, 'PAGA', ?, ?)
""", (
    data_pagamento,
    f"Pagamento de fatura {nome_cartao}",
    tot_fatura,
    conta_origem_id,
    data_pagamento,
    f"fatura_cartao:{cartao_id}:{mes_ano}"
))
conn.commit()

res_pago = saldo_service.calcular_saldo_consolidado(conn)
mp_pago = next(x for x in res_pago['contas'] if x['conta_id'] == conta_origem_id)['saldo_atual']
print(f"Após Pagar Fatura - Saldo MP: R$ {mp_pago} | Consolidado: R$ {res_pago['saldo_consolidado']}")
print(f"Diferença no saldo MP: R$ {float(mp_reaberto) - float(mp_pago):.2f} (deve ser exatamente {tot_fatura:.2f})")

conn.close()

