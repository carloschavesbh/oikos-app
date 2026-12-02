import sys
sys.path.append('.')
import sqlite3
from datetime import datetime

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

# Busca transações de novembro
cur.execute("SELECT id, data, descricao, valor, tipo, categoria, subcategoria, conta FROM transacoes WHERE strftime('%Y-%m', data) = '2026-11'")
cols = [d[0] for d in cur.description]
transacoes_nov = [dict(zip(cols, r)) for r in cur.fetchall()]

# Testa o item de 134.01
val = 134.01
tipo = 'despesa'
dt = '2026-11-02'

data_item = datetime.strptime(dt, "%Y-%m-%d").date()
matches = []
for tx in transacoes_nov:
    if tx["tipo"] == tipo and abs(float(tx["valor"] or 0) - val) < 0.05:
        data_tx = datetime.strptime(str(tx["data"])[:10], "%Y-%m-%d").date()
        dist_dias = abs((data_item - data_tx).days)
        if dist_dias <= 7:
            matches.append({
                "id": tx["id"],
                "data": str(tx["data"])[:10],
                "descricao": tx["descricao"],
                "valor": float(tx["valor"]),
                "categoria": tx["categoria"],
                "subcategoria": tx["subcategoria"],
                "conta": tx["conta"],
                "distancia_dias": dist_dias
            })

print(f"Matches encontrados para {val}: {len(matches)}")
for m in matches:
    print(" ", m)

conn.close()

