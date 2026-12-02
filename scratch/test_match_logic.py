import sys
sys.path.append('.')
import sqlite3
from datetime import datetime

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

# Carregar transações do período para testar matching
p_inicio = '2026-11-01'
p_fim = '2026-11-30'

cur.execute("""
    SELECT id, data, descricao, valor, tipo, categoria, subcategoria, conta, pago, status_pagamento
    FROM transacoes
    WHERE data >= ? AND data <= ?
""", (p_inicio, p_fim))
col_names = [d[0] for d in cur.description]
transacoes_db = [dict(zip(col_names, row)) for row in cur.fetchall()]

# Teste com Supermercados BH R$ 134.01
item = {
    "linha_num": 8,
    "data": "2026-11-02",
    "descricao": "Pagamento com Pix SUPERMERCADOS BH COMERCIO DE ALIMENTOS S",
    "valor": 134.01,
    "tipo": "despesa"
}

dt = item["data"]
val = item["valor"]
tipo = item["tipo"]
data_item = datetime.strptime(dt, "%Y-%m-%d").date()

candidatos_match = []
for tx in transacoes_db:
    if tx["tipo"] == tipo and abs(float(tx["valor"] or 0) - val) < 0.05:
        dist_dias = 999
        if data_item:
            try:
                data_tx = datetime.strptime(str(tx["data"])[:10], "%Y-%m-%d").date()
                dist_dias = abs((data_item - data_tx).days)
            except Exception:
                dist_dias = 999
        if dist_dias <= 7:
            candidatos_match.append({
                "id": tx["id"],
                "data": str(tx["data"])[:10],
                "descricao": tx["descricao"],
                "valor": float(tx["valor"] or 0),
                "categoria": tx.get("categoria") or "Outros",
                "subcategoria": tx.get("subcategoria") or "Geral",
                "conta": tx.get("conta") or "Mercado Pago",
                "distancia_dias": dist_dias
            })

candidatos_match.sort(key=lambda x: (x["distancia_dias"], x["id"]))

print("Candidatos encontrados:", len(candidatos_match))
print("Melhor match:", candidatos_match[0] if candidatos_match else None)

conn.close()

