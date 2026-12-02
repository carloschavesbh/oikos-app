import sys
sys.path.append('.')
import sqlite3
from conciliacao_service import processar_previa_importacao

conn = sqlite3.connect('financas_remodelacao.db')
with open(r'c:\Users\carlo\Downloads\Extrato novembro.csv', 'rb') as f:
    csv_bytes = f.read()

previa = processar_previa_importacao(csv_bytes, 'Extrato novembro.csv', 'Mercado Pago', conn)
print(f"Total de itens: {len(previa['itens'])}")
for idx, it in enumerate(previa['itens']):
    if '134' in str(it['valor']) or 'SUPERMERCADO' in it['descricao'].upper():
        print(f"Item #{idx+1} (Linha {it['linha_num']}): {it['data']} | {it['descricao']} | R$ {it['valor']} | Acao: {it['acao_sugerida']} | Match: {it['match_detalhe']} | ID: {it['transacao_id_sugerida']}")

conn.close()

