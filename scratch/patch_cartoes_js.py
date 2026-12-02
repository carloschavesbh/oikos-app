import sys

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

target_start = "  let ultimoCampoValorAlterado = 'base';"
target_end_marker = "      alert('Erro de conexão ao salvar alterações.');\n      btn.disabled = false;\n      btn.innerHTML = '<span>💾</span> Salvar';\n    }\n  }"

if target_start not in text:
    print("ERROR: target_start not found in text!")
    sys.exit(1)

if target_end_marker not in text:
    print("ERROR: target_end_marker not found in text!")
    sys.exit(1)

start_idx = text.find(target_start)
end_idx = text.find(target_end_marker) + len(target_end_marker)

print(f"Block found! start_idx={start_idx}, end_idx={end_idx}, length={end_idx - start_idx}")

new_js_block = """  // ==========================================
  // HIERARQUIA CERBASI: CATEGORIAS & SUBCATEGORIAS
  // ==========================================
  const CATEGORIAS_MAPA = {{ (categorias_subcategorias or {}) | tojson }};

  function preencherSelectSubcategorias(selectSub, categoria, subSelecionada = '') {
    if (!selectSub) return;
    selectSub.innerHTML = '<option value="">Selecione a subcategoria...</option>';
    const subs = CATEGORIAS_MAPA[categoria] || [];
    let encontrou = false;
    subs.forEach(s => {
      const opt = document.createElement('option');
      opt.value = s;
      opt.textContent = s;
      if (subSelecionada && s.toLowerCase().trim() === subSelecionada.toLowerCase().trim()) {
        opt.selected = true;
        encontrou = true;
      }
      selectSub.appendChild(opt);
    });
    // Se a subcategoria existente for personalizada e não estiver na lista padrão, adiciona como opção
    if (subSelecionada && !encontrou && subSelecionada.trim() !== '') {
      const opt = document.createElement('option');
      opt.value = subSelecionada;
      opt.textContent = subSelecionada;
      opt.selected = true;
      selectSub.appendChild(opt);
    }
  }

  function aoMudarCategoriaDespesaCartao() {
    const selCat = document.getElementById('despesa-cartao-categoria');
    const selSub = document.getElementById('despesa-cartao-subcategoria');
    if (selCat && selSub) {
      preencherSelectSubcategorias(selSub, selCat.value, '');
    }
  }

  function aoMudarCategoriaEditCompra() {
    const selCat = document.getElementById('edit-compra-categoria');
    const selSub = document.getElementById('edit-compra-subcategoria');
    if (selCat && selSub) {
      preencherSelectSubcategorias(selSub, selCat.value, '');
    }
  }

  // ==========================================
  // MÁSCARA MONETÁRIA BR (CENTAVOS DA DIREITA P/ ESQUERDA)
  // ==========================================
  function formatarMoedaCentavos(centavos) {
    const val = (centavos / 100).toFixed(2);
    const partes = val.split('.');
    partes[0] = partes[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.');
    return 'R$ ' + partes.join(',');
  }

  function parseMoedaBR(val) {
    if (!val && val !== 0) return 0.0;
    if (typeof val === 'number') return val;
    const digitos = String(val).replace(/\\D/g, '');
    if (!digitos) return 0.0;
    return parseInt(digitos, 10) / 100.0;
  }

  function setValorMoeda(input, valorFloat) {
    if (!input) return;
    const cents = Math.round((parseFloat(valorFloat) || 0.0) * 100);
    input.value = formatarMoedaCentavos(cents);
  }

  function aplicarMascaraMoeda(input) {
    if (!input) return 0.0;
    let digitos = input.value.replace(/\\D/g, '');
    if (!digitos) {
      input.value = 'R$ 0,00';
      return 0.0;
    }
    const cents = parseInt(digitos, 10);
    input.value = formatarMoedaCentavos(cents);
    return cents / 100.0;
  }

  function aoDigitarMoedaGenerico(input) {
    aplicarMascaraMoeda(input);
  }

  let ultimoCampoValorAlterado = 'base';

  function arredondar2(val) {
    return Math.round((val + Number.EPSILON) * 100) / 100;
  }

  function aoDigitarValorBase(input) {
    const vBase = aplicarMascaraMoeda(input);
    const inputJuros = document.getElementById('despesa-cartao-juros');
    const inputTotal = document.getElementById('despesa-cartao-total-fatura');
    if (ultimoCampoValorAlterado === 'total') {
      const vTotal = parseMoedaBR(inputTotal.value);
      if (vTotal > 0) {
        const vJuros = Math.max(0, arredondar2(vTotal - vBase));
        setValorMoeda(inputJuros, vJuros);
      } else {
        setValorMoeda(inputTotal, vBase);
      }
    } else {
      const vJuros = parseMoedaBR(inputJuros.value);
      const total = arredondar2(vBase + vJuros);
      setValorMoeda(inputTotal, total);
    }
    atualizarPreviaParcelasCartao();
  }

  function aoDigitarJuros(input) {
    ultimoCampoValorAlterado = 'juros';
    const vJuros = aplicarMascaraMoeda(input);
    const inputBase = document.getElementById('despesa-cartao-valor');
    const inputTotal = document.getElementById('despesa-cartao-total-fatura');
    const vBase = parseMoedaBR(inputBase.value);
    const total = arredondar2(vBase + vJuros);
    setValorMoeda(inputTotal, total);
    atualizarPreviaParcelasCartao();
  }

  function aoDigitarTotalFatura(input) {
    ultimoCampoValorAlterado = 'total';
    const total = aplicarMascaraMoeda(input);
    const inputBase = document.getElementById('despesa-cartao-valor');
    const inputJuros = document.getElementById('despesa-cartao-juros');
    const vBase = parseMoedaBR(inputBase.value);
    if (vBase > 0) {
      const vJuros = Math.max(0, arredondar2(total - vBase));
      setValorMoeda(inputJuros, vJuros);
    } else if (total > 0) {
      setValorMoeda(inputBase, total);
      setValorMoeda(inputJuros, 0);
    }
    atualizarPreviaParcelasCartao();
  }

  // Compatibilidade caso algum listener antigo chame os métodos anteriores
  function aoAlterarValorBase() {
    aoDigitarValorBase(document.getElementById('despesa-cartao-valor'));
  }
  function aoAlterarJuros() {
    aoDigitarJuros(document.getElementById('despesa-cartao-juros'));
  }
  function aoAlterarTotalFatura() {
    aoDigitarTotalFatura(document.getElementById('despesa-cartao-total-fatura'));
  }

  function aoAlternarCreditoReceita() {
    const chk = document.getElementById('despesa-cartao-creditar-receita');
    const bloco = document.getElementById('bloco-credito-receita');
    const inputDescRec = document.getElementById('despesa-cartao-desc-receita');
    const selCartao = document.getElementById('despesa-cartao-id');

    if (chk && chk.checked) {
      if (bloco) bloco.classList.remove('hidden');
      let nomeCartao = 'Cartão';
      if (selCartao && selCartao.selectedOptions && selCartao.selectedOptions[0]) {
        nomeCartao = selCartao.selectedOptions[0].text.split('(')[0].trim();
      }
      if (inputDescRec && !inputDescRec.value) {
        inputDescRec.value = `Empréstimo Pix Cartão - ${nomeCartao}`;
      }
    } else if (bloco) {
      bloco.classList.add('hidden');
    }
  }

  function atualizarPreviaParcelasCartao() {
    const inputBase = document.getElementById('despesa-cartao-valor');
    const inputJuros = document.getElementById('despesa-cartao-juros');
    const inputTotal = document.getElementById('despesa-cartao-total-fatura');
    const selectParcelas = document.getElementById('despesa-cartao-parcelas');
    const labelPrevia = document.getElementById('previa-parcelas-cartao-texto');
    const badgeTotalFatura = document.getElementById('despesa-cartao-total-fatura-badge');
    const badgeDetalheJuros = document.getElementById('detalhe-juros-fatura-badge');
    if (!selectParcelas || !labelPrevia) return;

    const baseVal = Math.max(0, parseMoedaBR(inputBase ? inputBase.value || '0' : '0'));
    const jurosVal = Math.max(0, parseMoedaBR(inputJuros ? inputJuros.value || '0' : '0'));
    let totalVal = parseMoedaBR(inputTotal ? inputTotal.value || '0' : '0');
    if (isNaN(totalVal) || totalVal <= 0) {
      totalVal = arredondar2(baseVal + jurosVal);
    }

    const parcelas = parseInt(selectParcelas.value || '1', 10);

    if (badgeTotalFatura) {
      badgeTotalFatura.textContent = totalVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
    }
    if (badgeDetalheJuros) {
      if (jurosVal > 0) {
        badgeDetalheJuros.textContent = `Líquido ${baseVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })} + Juros ${jurosVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}`;
        badgeDetalheJuros.classList.remove('hidden');
      } else {
        badgeDetalheJuros.textContent = `Sem juros adicionais`;
      }
    }

    if (totalVal <= 0) {
      labelPrevia.textContent = 'Informe o valor para simular as parcelas.';
      return;
    }

    if (parcelas <= 1) {
      if (jurosVal > 0) {
        labelPrevia.innerHTML = `À vista: <strong class="text-orange-600 dark:text-orange-400 font-black">${totalVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</strong> (inclui ${jurosVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })} de juros/encargos na fatura).`;
      } else {
        labelPrevia.innerHTML = `Total à vista na fatura: <strong class="text-orange-600 dark:text-orange-400 font-black">${totalVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</strong>`;
      }
    } else {
      const valorParcela = arredondar2(totalVal / parcelas);
      const somaParcelas = arredondar2(valorParcela * parcelas);
      const ajusteCentavo = arredondar2(totalVal - somaParcelas);
      let detalheTexto = `${parcelas}x de <strong class="text-orange-600 dark:text-orange-400 font-black">${valorParcela.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}</strong> = ${totalVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })}`;
      if (jurosVal > 0) {
        detalheTexto += ` <span class="text-rose-600 dark:text-rose-400 font-semibold">(juros de ${jurosVal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })} diluídos)</span>`;
      }
      if (ajusteCentavo !== 0) {
        detalheTexto += ` <span class="text-slate-400 text-[10px]">(ajuste de R$ ${ajusteCentavo > 0 ? '+' : ''}${ajusteCentavo.toFixed(2)} na 1ª parcela)</span>`;
      }
      labelPrevia.innerHTML = detalheTexto;
    }
  }

  function abrirModalDespesaCartao(cartaoId = null) {
    const modal = document.getElementById('modal-despesa-cartao');
    if (!modal) return;

    if (cartaoId) {
      const selectCartao = document.getElementById('despesa-cartao-id');
      if (selectCartao) selectCartao.value = cartaoId;
    }

    // Inicializa valores com máscara monetária
    setValorMoeda(document.getElementById('despesa-cartao-valor'), 0);
    setValorMoeda(document.getElementById('despesa-cartao-juros'), 0);
    setValorMoeda(document.getElementById('despesa-cartao-total-fatura'), 0);
    document.getElementById('despesa-cartao-desc').value = '';
    document.getElementById('despesa-cartao-parcelas').value = '1';

    aoMudarCategoriaDespesaCartao();
    aoMudarCartaoModalDespesa();
    atualizarOpcoesFaturasCartao();
    atualizarPreviaParcelasCartao();

    modal.classList.remove('hidden');
    modal.classList.add('flex');
  }

  function fecharModalDespesaCartao() {
    const modal = document.getElementById('modal-despesa-cartao');
    if (modal) {
      modal.classList.add('hidden');
      modal.classList.remove('flex');
    }
  }

  function aoMudarCartaoModalDespesa() {
    const sel = document.getElementById('despesa-cartao-id');
    if (!sel || !sel.selectedOptions || !sel.selectedOptions[0]) return;
    const opt = sel.selectedOptions[0];
    let titular = (opt.dataset.titular || 'Carlos').trim();
    if (titular.toLowerCase() === 'aparecida') {
      titular = 'Família';
    }
    definirResponsavelCartao(titular);
    atualizarOpcoesFaturasCartao();
  }

  function definirResponsavelCartao(nome) {
    document.querySelectorAll('.btn-resp-cartao').forEach(btn => {
      const isActive = (btn.dataset.resp === nome);
      if (isActive) {
        btn.className = 'btn-resp-cartao flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border-2 border-emerald-600 shadow-sm ring-2 ring-emerald-500/30';
      } else {
        btn.className = 'btn-resp-cartao flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800 hover:border-slate-400 dark:hover:border-slate-700';
      }
    });

    const hiddenInput = document.getElementById('despesa-cartao-responsavel');
    const inputOutro = document.getElementById('despesa-cartao-responsavel-outro');

    if (nome === 'Outro') {
      if (inputOutro) {
        inputOutro.classList.remove('hidden');
        inputOutro.focus();
        hiddenInput.value = inputOutro.value.trim() || 'Outro';
        inputOutro.oninput = () => {
          hiddenInput.value = inputOutro.value.trim() || 'Outro';
        };
      }
    } else {
      if (inputOutro) inputOutro.classList.add('hidden');
      hiddenInput.value = nome;
    }
  }

  async function salvarDespesaCartao(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-salvar-despesa-cartao');
    btn.disabled = true;
    btn.innerHTML = '<span>⏳</span> Salvando...';

    const cartaoId = document.getElementById('despesa-cartao-id').value;
    const valor = parseMoedaBR(document.getElementById('despesa-cartao-valor').value);
    const juros = parseMoedaBR(document.getElementById('despesa-cartao-juros').value);
    const totalFatura = parseMoedaBR(document.getElementById('despesa-cartao-total-fatura').value);

    const dataCompra = document.getElementById('despesa-cartao-data').value;
    const descricao = document.getElementById('despesa-cartao-desc').value.trim();
    const categoria = document.getElementById('despesa-cartao-categoria').value;
    const subcategoria = document.getElementById('despesa-cartao-subcategoria') ? document.getElementById('despesa-cartao-subcategoria').value.trim() : '';
    const responsavel = document.getElementById('despesa-cartao-responsavel').value.trim() || 'Carlos';
    const parcelas = parseInt(document.getElementById('despesa-cartao-parcelas').value || '1', 10);
    
    let faturaDestino = 'atual';
    const radiosFatura = document.getElementsByName('despesa_fatura_destino');
    for (let r of radiosFatura) {
      if (r.checked) {
        faturaDestino = r.value;
        break;
      }
    }

    const chkReceita = document.getElementById('despesa-cartao-creditar-receita');
    const creditarReceita = chkReceita ? chkReceita.checked : false;
    const selContaDest = document.getElementById('despesa-cartao-conta-destino');
    const contaDestinoId = creditarReceita && selContaDest ? parseInt(selContaDest.value || '0', 10) : null;
    const selCatRec = document.getElementById('despesa-cartao-categoria-receita');
    const categoriaReceita = creditarReceita && selCatRec ? selCatRec.value : null;
    const inputDescRec = document.getElementById('despesa-cartao-desc-receita');
    const descricaoReceita = creditarReceita && inputDescRec ? inputDescRec.value.trim() : null;

    const payload = {
      cartao_id: cartaoId,
      valor: valor,
      juros: juros,
      total_fatura: totalFatura,
      data_compra: dataCompra,
      descricao: descricao,
      categoria: categoria,
      subcategoria: subcategoria,
      responsavel: responsavel,
      parcelas: parcelas,
      fatura_destino: faturaDestino,
      creditar_receita: creditarReceita,
      conta_destino_id: contaDestinoId,
      categoria_receita: categoriaReceita,
      descricao_receita: descricaoReceita
    };

    try {
      const resp = await fetch('/api/cartoes/compras', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.href = `/cartoes?c=${cartaoId}`;
      } else {
        alert(res.erro || 'Erro ao registrar despesa no cartão.');
        btn.disabled = false;
        btn.innerHTML = '<span>💾</span> Salvar Despesa';
      }
    } catch (err) {
      alert('Erro de conexão ao salvar despesa.');
      btn.disabled = false;
      btn.innerHTML = '<span>💾</span> Salvar Despesa';
    }
  }

  // ==========================================
  // DRAWER LATERAL DE EDIÇÃO DA COMPRA
  // ==========================================
  let itemCompraAtivoDrawer = null;

  function abrirDrawerEditarCompraDoItem(item) {
    if (!item) return;
    itemCompraAtivoDrawer = item;

    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    document.getElementById('edit-compra-id').value = item.id;
    document.getElementById('edit-compra-desc').value = item.descricao_limpa || item.descricao || '';
    
    // Define valores com máscara monetária formatada
    setValorMoeda(document.getElementById('edit-compra-valor'), item.valor);
    setValorMoeda(document.getElementById('edit-compra-juros'), item.juros || 0);

    document.getElementById('edit-compra-data-compra').value = (item.data_compra || item.data || '').substring(0, 10);
    document.getElementById('edit-compra-data').value = (item.data_vencimento || item.data || '').substring(0, 10);

    const selCat = document.getElementById('edit-compra-categoria');
    if (selCat) {
      selCat.value = item.categoria || '';
    }
    const selSub = document.getElementById('edit-compra-subcategoria');
    preencherSelectSubcategorias(selSub, item.categoria || '', item.subcategoria || '');

    definirEditResponsavel(item.titular || 'Carlos');

    const drawer = document.getElementById('drawer-editar-compra');
    const panel = document.getElementById('drawer-panel');
    drawer.classList.remove('pointer-events-none', 'opacity-0');
    drawer.classList.add('pointer-events-auto', 'opacity-100');
    panel.classList.remove('translate-x-full');
    panel.classList.add('translate-x-0');
  }

  function fecharDrawerEditarCompra() {
    const drawer = document.getElementById('drawer-editar-compra');
    const panel = document.getElementById('drawer-panel');
    panel.classList.remove('translate-x-0');
    panel.classList.add('translate-x-full');
    drawer.classList.remove('opacity-100');
    drawer.classList.add('opacity-0');
    setTimeout(() => {
      drawer.classList.remove('pointer-events-auto');
      drawer.classList.add('pointer-events-none');
    }, 300);
  }

  function definirEditResponsavel(nome) {
    document.querySelectorAll('.btn-edit-resp').forEach(btn => {
      const isActive = (btn.dataset.editResp === nome);
      if (isActive) {
        btn.className = 'btn-edit-resp flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border-2 border-emerald-600 shadow-sm ring-2 ring-emerald-500/30';
      } else {
        btn.className = 'btn-edit-resp flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800 hover:border-slate-400 dark:hover:border-slate-700';
      }
    });
    const hidden = document.getElementById('edit-compra-titular');
    if (hidden) hidden.value = nome;
  }

  async function salvarEdicaoCompraCartao(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-salvar-drawer-compra');
    btn.disabled = true;
    btn.innerHTML = '<span>⏳</span> Salvando...';

    const id = document.getElementById('edit-compra-id').value;
    const descricao = document.getElementById('edit-compra-desc').value.trim();
    const valor = parseMoedaBR(document.getElementById('edit-compra-valor').value);
    const juros = parseMoedaBR(document.getElementById('edit-compra-juros').value);
    const dataCompra = document.getElementById('edit-compra-data-compra').value;
    const dataVenc = document.getElementById('edit-compra-data').value;
    const categoria = document.getElementById('edit-compra-categoria').value;
    const subcategoria = document.getElementById('edit-compra-subcategoria') ? document.getElementById('edit-compra-subcategoria').value.trim() : '';
    const titular = document.getElementById('edit-compra-titular').value;

    try {
      const resp = await fetch(`/api/cartoes/compras/${id}/editar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id,
          descricao,
          valor,
          juros,
          data_compra: dataCompra,
          data: dataVenc,
          categoria,
          subcategoria,
          titular
        })
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.reload();
      } else {
        alert(res.erro || 'Erro ao salvar alterações da compra.');
        btn.disabled = false;
        btn.innerHTML = '<span>💾</span> Salvar';
      }
    } catch (err) {
      alert('Erro de conexão ao salvar alterações.');
      btn.disabled = false;
      btn.innerHTML = '<span>💾</span> Salvar';
    }
  }

  async function desfazerPagamentoFaturaCartao() {
    {% if cartao_ativo %}
    const comprasIds = {{ cartao_ativo.compras | map(attribute='id') | list | tojson }};
    const cartaoId = {{ cartao_ativo.id | tojson }};
    const mesAno = {{ "%04d-%02d"|format(ano_selecionado, mes_selecionado) | tojson }};

    if (!confirm('Deseja estornar a baixa desta fatura e reabri-la para pagamento?')) {
      return;
    }

    try {
      const resp = await fetch('/api/cartoes/faturas/desfazer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          transacao_ids: comprasIds,
          cartao_id: cartaoId,
          mes_ano: mesAno
        })
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        if (typeof showToast === 'function') {
          showToast('Fatura Reaberta', res.mensagem || 'Fatura reaberta com sucesso!', false);
        }
        setTimeout(() => window.location.reload(), 300);
      } else {
        alert(res.erro || 'Erro ao desfazer pagamento da fatura.');
      }
    } catch (err) {
      alert('Erro de conexão ao reabrir fatura.');
    }
    {% endif %}
  }"""

new_text = text[:start_idx] + new_js_block + text[end_idx:]

with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
    f.write(new_text)

print("SUCCESS: Javascript block replaced with new mask and Cerbasi subcategory logic!")
