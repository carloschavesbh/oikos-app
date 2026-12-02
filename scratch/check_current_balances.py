import sys
sys.path.append('.')
import sqlite3
import saldo_service

conn = sqlite3.connect('financas_remodelacao.db')
res = saldo_service.calcular_saldo_consolidado(conn)
print("Saldo consolidado:", res.get("saldo_consolidado"))
for c in res.get("contas", []):
    print(f"Conta: {c['conta_nome']} (ID {c['conta_id']}) -> Saldo: {c['saldo_atual']}")

conn.close()
