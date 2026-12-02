import re

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Normalizar quebras de linha
c = c.replace('\r\n', '\n')

# 1. Atualizar baixarConta para abrir o modal global de baixa com juros e desconto
old_baixar_conta = '''  // Baixa Imediata com Toast e botão [Desfazer]
  async function baixarConta(id, desc) {'''

new_baixar_conta = '''  // Baixa com Modal Unificado (Juros, Desconto e Total Dinâmico)
  function baixarConta(id, desc, val, contaNome, contaId) {
    const linha = document.getElementById(`linha-tr-${id}`);
    const valorOriginal = val !== undefined ? val : (linha ? parseFloat(linha.dataset.valor || '0') : 0);
    const conta = contaNome || (linha ? (linha.dataset.conta || '') : '');
    const dataTransacao = linha ? (linha.dataset.dataIso || '') : '';

    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        id: id,
        desc: desc,
        valorOriginal: valorOriginal,
        contaNome: conta,
        contaId: contaId,
        dataPagamento: dataTransacao,
        titulo: 'Registrar Pagamento'
      });
      return;
    }
  }

  // Baixa Direta Fallback
  async function baixarContaLegado(id, desc) {'''

if old_baixar_conta in c:
    c = c.replace(old_baixar_conta, new_baixar_conta)
    print('[OK] baixarConta atualizado em lancamentos.html')
else:
    print('[AVISO] old_baixar_conta nao encontrado')

# 2. Atualizar baixarGrupo para abrir o modal global
old_baixar_grupo = '''  async function baixarGrupo(grupoId, ids, desc, val) {
    if (!ids || ids.length === 0) return;
    const msg = `Deseja registrar o pagamento de todos os ${ids.length} itens pendentes de "${desc}" (${val})?`;
    if (!confirm(msg)) return;'''

new_baixar_grupo = '''  function baixarGrupo(grupoId, ids, desc, val) {
    if (!ids || ids.length === 0) return;
    let valNum = 0;
    if (typeof val === 'number') {
      valNum = val;
    } else if (typeof val === 'string') {
      valNum = parseFloat(val.replace(/[^0-9,-]+/g, '').replace(',', '.')) || 0;
    }
    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        modo: 'grupo',
        ids: ids,
        desc: `${desc} (${ids.length} itens)`,
        valorOriginal: valNum,
        titulo: 'Registrar Pagamento do Grupo'
      });
      return;
    }'''

if old_baixar_grupo in c:
    c = c.replace(old_baixar_grupo, new_baixar_grupo)
    print('[OK] baixarGrupo atualizado em lancamentos.html')
else:
    print('[AVISO] old_baixar_grupo nao encontrado')

# 3. Adicionar data-valor e data-conta nas linhas tr da tabela para permitir leitura do valor e conta
c = re.sub(
    r'(<tr class="linha-transacao[^"]*"\s+data-tipo="\{\{\s*t\.tipo\s*\}\}"\s+data-pago="[^"]*")',
    r'\1 data-valor="{{ t.valor }}" data-conta="{{ t.conta }}"',
    c
)

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(c)

print('[OK] templates/lancamentos.html salvo com sucesso!')

