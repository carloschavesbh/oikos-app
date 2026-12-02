import sys
sys.path.append('.')
import sqlite3
import saldo_service

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

# Check items of Nov/2026
c.execute("""
    SELECT id, descricao, valor, pago, afeta_saldo_bancario, conta_id, conta
    FROM transacoes
    WHERE strftime('%Y-%m', data) = '2026-11' AND conta_id = 40
""")
items = c.fetchall()
tot = sum(r[2] for r in items)
print(f"Total compras Nov/2026 ({len(items)} itens): R$ {tot:.2f}")

# Check current balances
res_antes = saldo_service.calcular_saldo_consolidado(conn)
mp_antes = next(x for x in res_antes['contas'] if x['conta_id'] == 1)
print(f"Antes - Mercado Pago: R$ {mp_antes['saldo_atual']} | Consolidado: R$ {res_antes['saldo_consolidado']}")

conn.close()

