import sys

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

old_demo = """    if (urlParams.get('demo_modal_juros') === '1') {
      setTimeout(() => {
        abrirModalDespesaCartao();
        const v = document.getElementById('despesa-cartao-valor');
        const j = document.getElementById('despesa-cartao-juros');
        const d = document.getElementById('despesa-cartao-desc');
        const p = document.getElementById('despesa-cartao-parcelas');
        if (v) v.value = '170.00';
        if (j) j.value = '15.00';
        if (d) d.value = 'Compra no Cartão c/ Juros (Maquininha)';
        if (p) p.value = '2';
        atualizarPreviaParcelasCartao();
        definirResponsavelCartao('Família');
      }, 400);
    }
    if (urlParams.get('demo_drawer') === '1') {
      setTimeout(() => {
        const primeiroItem = {{ (cartao_ativo.compras[0] if (cartao_ativo and cartao_ativo.compras) else None) | tojson }};
        if (primeiroItem) {
          abrirDrawerEditarCompraDoItem(primeiroItem);
        }
      }, 300);
    }
    if (urlParams.get('demo_modal_casado') === '1') {
      setTimeout(() => {
        abrirModalDespesaCartao();
        const v = document.getElementById('despesa-cartao-valor');
        const t = document.getElementById('despesa-cartao-total-fatura');
        const d = document.getElementById('despesa-cartao-desc');
        const chk = document.getElementById('despesa-cartao-creditar-receita');
        if (v) v.value = '750.00';
        if (t) t.value = '892.52';
        aoAlterarTotalFatura();
        if (d) d.value = 'Empréstimo Pix Crédito Inter';
        if (chk) {
          chk.checked = true;
          aoAlternarCreditoReceita();
        }
        definirResponsavelCartao('Carlos');
      }, 400);
    }"""

new_demo = """    if (urlParams.get('demo_modal_juros') === '1') {
      setTimeout(() => {
        abrirModalDespesaCartao();
        const v = document.getElementById('despesa-cartao-valor');
        const j = document.getElementById('despesa-cartao-juros');
        const d = document.getElementById('despesa-cartao-desc');
        const p = document.getElementById('despesa-cartao-parcelas');
        if (v) setValorMoeda(v, 170.00);
        if (j) setValorMoeda(j, 15.00);
        if (d) d.value = 'Compra no Cartão c/ Juros (Maquininha)';
        if (p) p.value = '2';
        aoDigitarJuros(j);
        definirResponsavelCartao('Família');
      }, 400);
    }
    if (urlParams.get('demo_drawer') === '1') {
      setTimeout(() => {
        const primeiroItem = {{ (cartao_ativo.compras[0] if (cartao_ativo and cartao_ativo.compras) else None) | tojson }};
        if (primeiroItem) {
          abrirDrawerEditarCompraDoItem(primeiroItem);
        }
      }, 300);
    }
    if (urlParams.get('demo_modal_casado') === '1') {
      setTimeout(() => {
        abrirModalDespesaCartao();
        const v = document.getElementById('despesa-cartao-valor');
        const t = document.getElementById('despesa-cartao-total-fatura');
        const d = document.getElementById('despesa-cartao-desc');
        const chk = document.getElementById('despesa-cartao-creditar-receita');
        if (v) setValorMoeda(v, 750.00);
        if (t) setValorMoeda(t, 892.52);
        aoDigitarTotalFatura(t);
        if (d) d.value = 'Empréstimo Pix Crédito Inter';
        if (chk) {
          chk.checked = true;
          aoAlternarCreditoReceita();
        }
        definirResponsavelCartao('Carlos');
      }, 400);
    }"""

if old_demo in text:
    text = text.replace(old_demo, new_demo, 1)
    with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
        f.write(text)
    print("SUCCESS: Demo hooks updated with setValorMoeda!")
else:
    print("ERROR: old_demo not found!")

