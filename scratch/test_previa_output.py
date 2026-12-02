import sys
sys.path.append('.')
import sqlite3
from conciliacao_service import processar_previa_importacao

conn = sqlite3.connect('financas_remodelacao.db')
with open(r'c:\Users\carlo\Downloads\Extrato novembro.csv', 'rb') as f:
    csv_bytes = f.read()

previa = processar_previa_importacao(csv_bytes, 'Extrato novembro.csv', 'Mercado Pago', conn)
print("Total itens:", len(previa['itens']))

# Verificar Linha 8 (Supermercados BH)
item8 = previa['itens'][4] # 5th item
print("Item #5 (Linha 8):")
print("  data:", item8['data'])
print("  descricao:", item8['descricao'])
print("  descricao_editada:", item8.get('descricao_editada'))
print("  valor:", item8['valor'])
print("  acao_sugerida:", item8['acao_sugerida'])
print("  match_transacao:", item8.get('match_transacao'))
print("  match_candidatos:", item8.get('match_candidatos'))

conn.close()

