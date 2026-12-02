with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace('\r\n', '\n')

old_script_block = '''  // Pagar Fatura do Cartão via Modal Unificado com suporte a Juros/Desconto
  function pagarFaturaCartao() {
    const comprasPendentes = {{ crd.compras | selectattr('pago', 'equalto', 0) | map(attribute='id') | list | tojson }};
    const totalFatura = {{ crd.total_fatura | tojson }};
    const nomeCartao = {{ crd.nome | tojson }};
    const mesAno = {{ nome_mes_ano | tojson }};

    if (!comprasPendentes || comprasPendentes.length === 0) {
      if (typeof showToast === 'function') {
        showToast('Fatura Liquidada', 'Todos os lançamentos desta fatura já constam como quitados.', false);
      } else {
        alert('Esta fatura já está quitada.');
      }
      return;
    }

    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        modo: 'grupo',
        ids: comprasPendentes,
        desc: `Fatura ${nomeCartao} - ${mesAno} (${comprasPendentes.length} compras)`,
        valorOriginal: totalFatura,
        titulo: 'Pagar Fatura do Cartão'
      });
    }
  }'''

new_script_block = '''  // Pagar Fatura do Cartão via Modal Unificado com suporte a Juros/Desconto
  function pagarFaturaCartao() {
    {% if cartao_ativo %}
    const comprasPendentes = {{ cartao_ativo.compras | selectattr('pago', 'equalto', 0) | map(attribute='id') | list | tojson }};
    const totalFatura = {{ cartao_ativo.total_fatura | tojson }};
    const nomeCartao = {{ cartao_ativo.nome | tojson }};
    const mesAno = {{ nome_mes_ano | tojson }};

    if (!comprasPendentes || comprasPendentes.length === 0) {
      if (typeof showToast === 'function') {
        showToast('Fatura Liquidada', 'Todos os lançamentos desta fatura já constam como quitados.', false);
      } else {
        alert('Esta fatura já está quitada.');
      }
      return;
    }

    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        modo: 'grupo',
        ids: comprasPendentes,
        desc: `Fatura ${nomeCartao} - ${mesAno} (${comprasPendentes.length} compras)`,
        valorOriginal: totalFatura,
        titulo: 'Pagar Fatura do Cartão'
      });
    }
    {% else %}
    if (typeof showToast === 'function') {
      showToast('Nenhum Cartão', 'Nenhum cartão selecionado para pagamento.', true);
    }
    {% endif %}
  }'''

if old_script_block in c:
    c = c.replace(old_script_block, new_script_block)
    print('[OK] Script de pagamento de fatura corrigido com cartao_ativo!')
else:
    print('[AVISO] old_script_block nao encontrado')

with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
    f.write(c)

