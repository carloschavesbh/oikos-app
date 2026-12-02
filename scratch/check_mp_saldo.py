import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.getcwd())
import saldo_service

conn = sqlite3.connect('financas_remodelacao.db')
saldo_mp = saldo_service.calcular_saldo_conta(conn, 1)
print("Saldo Mercado Pago:", saldo_mp["saldo_atual"])

# Check if there is already any transaction on MP for fatura nov/2026:
c = conn.cursor()
c.execute("SELECT id, data, descricao, valor, pago, afeta_saldo_bancario FROM transacoes WHERE conta_id = 1 AND data LIKE '2026-11%'")
for r in c.fetchall():
    print(r)
