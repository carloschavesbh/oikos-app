import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.getcwd())
import saldo_service

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

# Check if there is already an invoice payment for 2026-11 on Mercado Pago:
c.execute("SELECT id, data, descricao, valor FROM transacoes WHERE categoria = 'Pagamento de fatura' AND data LIKE '2026-11%'")
rows = c.fetchall()
print("Existing fatura payment on MP for 2026-11:", rows)

if not rows:
    c.execute("""
        INSERT INTO transacoes
        (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, data_liquidacao, ref_externa, juros, desconto)
        VALUES ('2026-11-06', 'Pagamento de fatura Cartão Inter Aparecida', 1935.12, 'despesa', 'Pagamento de fatura', 'Mercado Pago', 1, 1, 1, 'PAGA', '2026-11-06', 'fatura_cartao:40:2026-11', 0.0, 0.0)
    """)
    conn.commit()
    print("Inserted consolidated invoice payment for 2026-11 on Mercado Pago!")

s = saldo_service.calcular_saldo_conta(conn, 1)
print("Saldo Mercado Pago:", s["saldo_atual"])

# Verify the 9 items on Cartao Inter Aparecida:
c.execute("SELECT count(*), sum(valor), sum(pago) FROM transacoes WHERE conta_id = 40 AND strftime('%Y-%m', data) = '2026-11'")
print("Nov 2026 items on card 40:", c.fetchone())

conn.close()

