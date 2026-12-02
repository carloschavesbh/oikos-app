import sys
sys.path.append('.')
import sqlite3
import shutil
import os
from conciliacao_service import (
    processar_previa_importacao,
    registrar_lote_pendente,
    aplicar_lote_conciliacao
)

# 1. Carregar prévia de novembro (28 movimentações)
CSV_PATH = r"c:\Users\carlo\Downloads\Extrato novembro.csv"
with open(CSV_PATH, 'rb') as f:
    csv_bytes = f.read()

TEST_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_validacao_conciliacao.db"
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)
shutil.copy2('financas_remodelacao.db', TEST_DB)

conn = sqlite3.connect(TEST_DB)

previa = processar_previa_importacao(csv_bytes, 'Extrato novembro.csv', 'Mercado Pago', conn)

print("=== 1. VALIDAÇÃO DA PRÉVIA DE NOVEMBRO ===")
print(f"Total de movimentações: {len(previa['itens'])} (Esperado: 28)")
assert len(previa['itens']) == 28, "Total deve ser 28"

print("\n=== 2. VALIDAÇÃO DA LINHA 8 (SUPERMERCADOS BH R$ 134,01) ===")
# Linha 8 do extrato é o item de índice 4 (linha_num = 8 no arquivo)
item_bh = next(it for it in previa['itens'] if it['linha_num'] == 8)
print(f"Linha #{item_bh['linha_num']}:")
print(f"  Data: {item_bh['data']}")
print(f"  Descrição no Extrato: {item_bh['descricao']}")
print(f"  Valor: R$ {item_bh['valor']:.2f}")
print(f"  Ação Sugerida: {item_bh['acao_sugerida']}")
match = item_bh['match_transacao']
print("  Detalhes do Lançamento Encontrado no Banco:")
print(f"    * ID: {match['id']}")
print(f"    * Data Original Cadastrada: {match['data']}")
print(f"    * Descrição Cadastrada: {match['descricao']}")
print(f"    * Categoria / Subcategoria: {match['categoria']} / {match['subcategoria']}")
print(f"    * Conta Vinculada: {match['conta']}")
print(f"    * Valor: R$ {match['valor']:.2f}")

assert match['id'] == 2674, "ID do lançamento deve ser 2674"
assert abs(match['valor'] - 134.01) < 0.01, "Valor deve ser 134.01"
assert "Supermercado BH" in match['descricao'], "Descrição deve ser Supermercado BH"

print("\n=== 3. VALIDAÇÃO DE EDIÇÃO DE DESCRIÇÃO EM LINHA NOVA ===")
# Item linha 6: Pagamento com Pix EMPREENDIMENTOS IRMAOS ALVES MIRANDA LTDA (-20.29)
item_edit = next(it for it in previa['itens'] if 'ALVES' in it['descricao'])
print(f"Original: {item_edit['descricao']}")
nova_desc = "Padaria Irmãos Alves - Café da Manhã"
item_edit['descricao_editada'] = nova_desc
print(f"Editada pelo usuário: {nova_desc}")

# Salvar rascunho
lote_id = registrar_lote_pendente(previa, conn)
print(f"Lote registrado: #{lote_id}")

# Confirmar conciliação aplicando as decisões
decisoes = []
for idx, it in enumerate(previa['itens']):
    decisoes.append({
        "item_id": idx + 1,
        "acao": it['acao_sugerida'],
        "transacao_id": it.get('transacao_id_sugerida'),
        "descricao": it.get('descricao_editada') or it['descricao'],
        "categoria": it['categoria_sugerida'],
        "subcategoria": it['subcategoria_sugerida'],
        "motivo": "Aprovado no teste"
    })

resumo = aplicar_lote_conciliacao(lote_id, decisoes, conn)
print(f"Resumo da aplicação: {resumo}")

# Verificar se a transação nova foi criada com a descrição editada!
cur = conn.cursor()
cur.execute("SELECT id, data, descricao, valor, tipo, lote_importacao_id FROM transacoes WHERE lote_importacao_id = ? AND valor = 20.29", (lote_id,))
tx_criada = cur.fetchone()
print(f"\nTransação criada no banco definitivo:")
print(f"  ID: {tx_criada[0]}")
print(f"  Data: {tx_criada[1]}")
print(f"  Descrição gravada: '{tx_criada[2]}'")
print(f"  Valor: R$ {tx_criada[3]:.2f}")
print(f"  Lote ID: {tx_criada[5]}")

assert tx_criada[2] == nova_desc, f"Descrição gravada '{tx_criada[2]}' deve ser igual à descrição editada '{nova_desc}'!"

# Verificar se o lançamento ID 2674 foi conciliado
cur.execute("SELECT id, descricao, valor, conciliado_com_extrato, lote_importacao_id FROM transacoes WHERE id = 2674")
tx_bh = cur.fetchone()
print(f"\nLançamento ID 2674 vinculado:")
print(f"  ID: {tx_bh[0]}")
print(f"  Descrição: {tx_bh[1]}")
print(f"  Conciliado com Extrato: {tx_bh[3]}")
print(f"  Lote ID: {tx_bh[4]}")

assert tx_bh[3] == 1, "Transação 2674 deve estar conciliada (conciliado_com_extrato=1)"
assert tx_bh[4] == lote_id, f"Transação 2674 deve estar vinculada ao lote {lote_id}"

conn.close()
print("\n>>> TODOS OS TESTES PASSARAM COM 100% DE SUCESSO! <<<")

