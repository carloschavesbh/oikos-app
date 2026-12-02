import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.append('.')
import sqlite3
from datetime import datetime
from conciliacao_service import parse_csv_mercado_pago

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cur.execute("SELECT id, data, descricao, valor, tipo, categoria, subcategoria, conta FROM transacoes WHERE strftime('%Y-%m', data) = '2026-11'")
cols = [d[0] for d in cur.description]
transacoes_nov = [dict(zip(cols, r)) for r in cur.fetchall()]

with open(r'c:\Users\carlo\Downloads\Extrato novembro.csv', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

dados_csv = parse_csv_mercado_pago(text)
print(f"Total transações no CSV: {len(dados_csv['transacoes'])}")

for it in dados_csv['transacoes']:
    val = it['valor']
    tipo = it['tipo']
    dt = it['data']
    try:
        data_item = datetime.strptime(dt, "%Y-%m-%d").date()
    except:
        data_item = None
    
    matches = []
    for tx in transacoes_nov:
        if tx["tipo"] == tipo and abs(float(tx["valor"] or 0) - val) < 0.05:
            dist_dias = 999
            if data_item:
                try:
                    data_tx = datetime.strptime(str(tx["data"])[:10], "%Y-%m-%d").date()
                    dist_dias = abs((data_item - data_tx).days)
                except:
                    pass
            if dist_dias <= 7:
                matches.append(tx)
    if matches:
        print(f"Linha {it['linha_num']} ({dt}) - {it['descricao']} (R$ {val:.2f}) -> {len(matches)} matches: {[m['id'] for m in matches]}")

conn.close()

