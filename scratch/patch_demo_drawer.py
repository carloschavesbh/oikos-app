path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = """  // Suporte a visualização/screenshot automatizado de demonstração
  window.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('demo_modal_pagar_fatura') === '1') {
      setTimeout(() => {
        abrirModalPagarFaturaCartao();
      }, 300);
    }
    if (urlParams.get('demo_editar_cartao') === '1') {
      setTimeout(() => {
        abrirModalEditarCartao(1, 'Cartão Inter Aparecida', 'Mastercard', 5000, 1, 10, '0000', 'Carlos', '#ff7a00', 'inter');
      }, 300);
    }
    if (urlParams.get('demo_modal_juros') === '1') {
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
    if (urlParams.get('demo_drawer') === '1' || urlParams.get('demo_drawer_juros') === '1') {
      setTimeout(() => {
        const compras = {{ (cartao_ativo.compras if (cartao_ativo and cartao_ativo.compras) else []) | tojson }};
        const itemEmp = compras.find(it => it.id === 2725) || (compras.length ? compras[0] : null);
        if (itemEmp && itemEmp.id) {
          abrirEdicaoCompraCartao(itemEmp.id);
          const chkRec = document.getElementById('edit-compra-creditar-receita');
          if (chkRec) {
            chkRec.checked = true;
            aoAlternarCreditoReceitaDrawer();
          }
        }
      }, 400);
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
    }
  });"""

replacement = """  // Suporte a visualização/screenshot automatizado de demonstração
  function verificarParametrosDemo() {
    const urlParams = new URLSearchParams(window.location.search);
    const editarId = urlParams.get('editar_id') || urlParams.get('editar_compra_id');
    if (editarId) {
      setTimeout(() => {
        abrirEdicaoCompraCartao(editarId);
      }, 100);
      return;
    }
    if (urlParams.get('demo_modal_pagar_fatura') === '1') {
      setTimeout(() => {
        abrirModalPagarFaturaCartao();
      }, 150);
    }
    if (urlParams.get('demo_editar_cartao') === '1') {
      setTimeout(() => {
        abrirModalEditarCartao(1, 'Cartão Inter Aparecida', 'Mastercard', 5000, 1, 10, '0000', 'Carlos', '#ff7a00', 'inter');
      }, 150);
    }
    if (urlParams.get('demo_modal_juros') === '1') {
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
      }, 200);
    }
    if (urlParams.get('demo_drawer') === '1' || urlParams.get('demo_drawer_juros') === '1') {
      setTimeout(() => {
        const itemEmp = COMPRAS_FATURA_MAP["21"] || Object.values(COMPRAS_FATURA_MAP)[0];
        if (itemEmp && itemEmp.id) {
          abrirEdicaoCompraCartao(itemEmp.id);
        }
      }, 150);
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
      }, 200);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', verificarParametrosDemo);
  } else {
    verificarParametrosDemo();
  }"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Atualizado com sucesso!")
else:
    print("Target nao encontrado!")
