
  const BANCOS_CARTOES_CATALOGO = [
    { id: 'inter', nome: 'Banco Inter', slug: 'inter.svg', cor: '#ff7a00' },
    { id: 'nubank', nome: 'Nubank', slug: 'nubank.svg', cor: '#820ad1' },
    { id: 'mercadopago', nome: 'Mercado Pago', slug: 'mercadopago.svg', cor: '#009ee3' },
    { id: 'itau', nome: 'Itaú', slug: 'itau.svg', cor: '#ec7000' },
    { id: 'bradesco', nome: 'Bradesco', slug: 'bradesco.svg', cor: '#cc092f' },
    { id: 'caixa', nome: 'Caixa Econômica', slug: 'caixa.svg', cor: '#005ca9' },
    { id: 'bb', nome: 'Banco do Brasil', slug: 'bb.svg', cor: '#003882' },
    { id: 'santander', nome: 'Santander', slug: 'santander.svg', cor: '#cc0000' },
    { id: 'c6', nome: 'C6 Bank', slug: 'c6.svg', cor: '#242424' },
    { id: 'picpay', nome: 'PicPay', slug: 'picpay.svg', cor: '#11c76f' },
    { id: 'pagbank', nome: 'PagBank', slug: 'pagbank.svg', cor: '#00a868' },
    { id: 'stone', nome: 'Stone', slug: 'stone.svg', cor: '#00a868' },
    { id: 'sicoob', nome: 'Sicoob', slug: 'sicoob.svg', cor: '#003641' },
    { id: 'sicredi', nome: 'Sicredi', slug: 'sicredi.svg', cor: '#005a2b' },
    { id: 'btg', nome: 'BTG Pactual', slug: 'btg.svg', cor: '#001e38' },
    { id: 'xp', nome: 'XP Investimentos', slug: 'xp.svg', cor: '#000000' },
    { id: 'safra', nome: 'Safra', slug: 'safra.svg', cor: '#0f1f38' },
    { id: 'bmg', nome: 'BMG', slug: 'bmg.svg', cor: '#ff5a00' },
    { id: 'original', nome: 'Banco Original', slug: 'original.svg', cor: '#00a859' },
    { id: '99pay', nome: '99Pay', slug: '99pay.svg', cor: '#fab612' },
    { id: 'carteira', nome: 'Outro / Cartão', slug: 'carteira.svg', cor: '#ea580c' }
  ];

  function renderizarGridBancosCartao(slugSelecionado = 'inter.svg') {
    const container = document.getElementById('grid-bancos-cartao');
    if (!container) return;
    container.innerHTML = '';

    BANCOS_CARTOES_CATALOGO.forEach(b => {
      const isSelected = (b.slug === slugSelecionado || b.slug === (slugSelecionado || '').split('/').pop());
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `flex flex-col items-center justify-center p-1.5 rounded-xl border transition-all duration-150 cursor-pointer text-center group ${
        isSelected 
          ? 'bg-orange-500/20 border-orange-500 shadow-sm ring-2 ring-orange-500/50' 
          : 'bg-slate-900 border-slate-800 hover:border-slate-700'
      }`;
      btn.onclick = () => selecionarBancoCartao(b);

      btn.innerHTML = `
        <div class="w-7 h-7 rounded-lg flex items-center justify-center p-1 bg-white/10 border border-slate-700 shrink-0 overflow-hidden">
          <img src="/static/img/bancos/${b.slug}" onerror="this.onerror=null; this.src='/static/img/bancos/carteira.svg';" alt="${b.nome}" class="w-full h-full object-contain">
        </div>
        <span class="text-[9px] font-bold text-slate-300 group-hover:text-white mt-1 line-clamp-1 leading-tight">${b.nome.replace('Banco ', '')}</span>
      `;
      container.appendChild(btn);
    });
  }

  function selecionarBancoCartao(b, atualizarCorENome = true) {
    document.getElementById('cartao-icone').value = b.slug;
    const previewImg = document.getElementById('cartao-preview-img');
    if (previewImg) {
      previewImg.src = `/static/img/bancos/${b.slug}`;
    }

    if (atualizarCorENome) {
      const inputCor = document.getElementById('cartao-cor');
      if (inputCor && b.cor) {
        inputCor.value = b.cor;
      }
      const inputNome = document.getElementById('cartao-nome');
      if (inputNome && !inputNome.value.trim()) {
        inputNome.value = `Cartão ${b.nome.replace('Banco ', '')}`;
      }
    }

    renderizarGridBancosCartao(b.slug);
  }

  function selecionarCartao(id) {
    document.querySelectorAll('.secao-cartao').forEach(el => el.classList.add('hidden'));
    const ativo = document.getElementById(`cartao-bloco-${id}`);
    if (ativo) ativo.classList.remove('hidden');

    document.querySelectorAll('.tab-btn-cartao').forEach(btn => {
      btn.className = 'tab-btn-cartao px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 text-slate-400 hover:text-white';
    });
    const tabAtiva = document.getElementById(`tab-card-${id}`);
    if (tabAtiva) {
      tabAtiva.className = 'tab-btn-cartao px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 bg-orange-600 text-white shadow';
    }
  }

  function abrirModalNovoCartao() {
    document.getElementById('modal-cartao-titulo').innerHTML = '<span>💳</span> Novo Cartão de Crédito';
    document.getElementById('cartao-id').value = '';
    document.getElementById('cartao-nome').value = '';
    document.getElementById('cartao-bandeira').value = 'Mastercard';
    document.getElementById('cartao-limite').value = '';
    document.getElementById('cartao-fechamento').value = '1';
    document.getElementById('cartao-vencimento').value = '7';
    document.getElementById('cartao-digitos').value = '';
    document.getElementById('cartao-titular').value = 'Carlos';
    document.getElementById('cartao-cor').value = '#ea580c';
    document.getElementById('cartao-icone').value = 'inter.svg';

    selecionarBancoCartao(BANCOS_CARTOES_CATALOGO[0], false);

    const modal = document.getElementById('modal-cartao');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
  }

  function abrirModalEditarCartao(id, nome, bandeira, limite, fechamento, vencimento, digitos, titular, cor, icone) {
    document.getElementById('modal-cartao-titulo').innerHTML = '<span>✏️</span> Editar Cartão de Crédito';
    document.getElementById('cartao-id').value = id;
    document.getElementById('cartao-nome').value = nome || '';
    document.getElementById('cartao-bandeira').value = bandeira || 'Mastercard';
    document.getElementById('cartao-limite').value = limite || 0;
    document.getElementById('cartao-fechamento').value = fechamento || 1;
    document.getElementById('cartao-vencimento').value = vencimento || 7;
    document.getElementById('cartao-digitos').value = digitos || '0000';
    document.getElementById('cartao-titular').value = titular || 'Carlos';
    document.getElementById('cartao-cor').value = cor || '#ea580c';

    const slugIcone = (icone || '').split('/').pop() || 'inter.svg';
    document.getElementById('cartao-icone').value = slugIcone;

    const bancoEncontrado = BANCOS_CARTOES_CATALOGO.find(b => b.slug.toLowerCase() === slugIcone.toLowerCase()) || { slug: slugIcone, nome: nome || 'Cartão', cor: cor || '#ea580c' };
    selecionarBancoCartao(bancoEncontrado, false);

    const modal = document.getElementById('modal-cartao');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
  }

  function fecharModalCartao() {
    const modal = document.getElementById('modal-cartao');
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  async function salvarCartao(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-salvar-cartao');
    btn.disabled = true;
    btn.textContent = 'Salvando...';

    const payload = {
      id: document.getElementById('cartao-id').value || null,
      nome: document.getElementById('cartao-nome').value.trim(),
      bandeira: document.getElementById('cartao-bandeira').value,
      limite: parseFloat(document.getElementById('cartao-limite').value || '0'),
      fechamento: parseInt(document.getElementById('cartao-fechamento').value || '1', 10),
      vencimento: parseInt(document.getElementById('cartao-vencimento').value || '7', 10),
      ultimos_digitos: (document.getElementById('cartao-digitos').value || '0000').trim(),
      titular: (document.getElementById('cartao-titular').value || 'Carlos').trim(),
      cor: document.getElementById('cartao-cor').value || '#ea580c',
      icone: document.getElementById('cartao-icone').value || 'inter.svg'
    };

    try {
      const resp = await fetch('/api/cartoes/salvar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.href = `/cartoes?c=${res.cartao_id || ''}`;
      } else {
        alert(res.erro || 'Não foi possível salvar o cartão.');
        btn.disabled = false;
        btn.textContent = 'Salvar Cartão';
      }
    } catch (err) {
      alert('Erro de comunicação ao salvar cartão.');
      btn.disabled = false;
      btn.textContent = 'Salvar Cartão';
    }
  }

  async function excluirCartao(id, nome) {
    if (!confirm(`Deseja realmente excluir o cartão "${nome}"?\n\nAs transações financeiras registradas serão mantidas no histórico.`)) {
      return;
    }
    try {
      const resp = await fetch(`/api/cartoes/${id}/excluir`, {
        method: 'POST'
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.href = '/cartoes';
      } else {
        alert(res.erro || 'Erro ao excluir cartão.');
      }
    } catch (err) {
      alert('Erro de comunicação ao excluir cartão.');
    }
  }

  function toggleMenuAcoesCartao(e, menuId) {
    if (e) e.stopPropagation();
    const menu = document.getElementById(menuId);
    const estavaAberto = menu && !menu.classList.contains('hidden');
    fecharTodosMenusCartao();
    if (menu && !estavaAberto) {
      menu.classList.remove('hidden');
    }
  }

  function fecharTodosMenusCartao() {
    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));
  }

  document.addEventListener('click', fecharTodosMenusCartao);


  // ==========================================
  // FUNÇÕES: MODAL DE DESPESAS NO CARTÃO
  // ==========================================

  function abrirModalDespesaCartao(cartaoId = null) {
    const modal = document.getElementById('modal-despesa-cartao');
    if (!modal) return;

    if (cartaoId) {
      const selectCartao = document.getElementById('despesa-cartao-id');
      if (selectCartao) selectCartao.value = cartaoId;
    }

    // Inicializa valores
    document.getElementById('despesa-cartao-valor').value = '';
    const inputJurosModal = document.getElementById('despesa-cartao-juros');
    if (inputJurosModal) inputJurosModal.value = '0.00';
    document.getElementById('despesa-cartao-desc').value = '';
    document.getElementById('despesa-cartao-subcategoria').value = '';
    document.getElementById('despesa-cartao-parcelas').value = '1';

    // Define responsável padrão com base no titular do cartão selecionado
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
      titular = 'Carlos';
    }
    definirResponsavelCartao(titular || 'Carlos');
    atualizarOpcoesFaturasCartao();
    atualizarPreviaParcelasCartao();
  }

  function definirResponsavelCartao(resp) {
    const inputResp = document.getElementById('despesa-cartao-responsavel');
    const inputOutro = document.getElementById('despesa-cartao-responsavel-outro');
    const container = document.getElementById('grid-responsavel-cartao');
    const respClean = (resp || 'Carlos').trim();

    if (inputResp) inputResp.value = respClean;

    if (respClean.toLowerCase() === 'outro') {
      if (inputOutro) {
        inputOutro.classList.remove('hidden');
        inputOutro.focus();
        if (inputResp) inputResp.value = inputOutro.value || 'Outro';
        inputOutro.oninput = () => { if (inputResp) inputResp.value = inputOutro.value || 'Outro'; };
      }
    } else {
      if (inputOutro) inputOutro.classList.add('hidden');
    }

    if (!container) return;
    const buttons = container.querySelectorAll('[data-resp]');
    let achou = false;

    buttons.forEach(btn => {
      const bResp = (btn.getAttribute('data-resp') || '').trim();
      const isActive = (bResp.toLowerCase() === respClean.toLowerCase());

      if (isActive) {
        achou = true;
        // Estado ativo destacado: fundo preenchido, texto em branco semibold, borda ativa e sombra leve
        btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border border-emerald-600 shadow-sm';
      } else {
        // Estado neutro inativo
        btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700';
      }
    });

    if (!achou && respClean && respClean.toLowerCase() !== 'a confirmar') {
      buttons.forEach(btn => {
        if ((btn.getAttribute('data-resp') || '').toLowerCase() === 'outro') {
          btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border border-emerald-600 shadow-sm';
          if (inputOutro) {
            inputOutro.classList.remove('hidden');
            inputOutro.value = respClean;
          }
        }
      });
    }
  }

  function aoMudarCategoriaDespesaCartao() {
    // Sincronização opcional
  }

  function calcularCicloFaturasCartaoJS(diaFech, diaVenc, dataCompraStr) {
    let dtCompra = new Date();
    if (dataCompraStr) {
      const parts = dataCompraStr.split('-');
      if (parts.length === 3) {
        dtCompra = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
      }
    }

    const diaC = dtCompra.getDate();
    const mesC = dtCompra.getMonth(); // 0-11
    const anoC = dtCompra.getFullYear();

    // Ciclo de Fechamento da Fatura Aberta para esta compra:
    // Se dia da compra > dia de fechamento, a fatura do mês corrente já fechou; pertence ao fechamento do mês seguinte.
    let mesFech, anoFech;
    if (diaC > diaFech) {
      mesFech = mesC + 1;
      anoFech = anoC + Math.floor(mesFech / 12);
      mesFech = mesFech % 12;
    } else {
      mesFech = mesC;
      anoFech = anoC;
    }

    // Mês do Vencimento correspondente ao fechamento
    let mesVencAtual, anoVencAtual;
    if (diaVenc < diaFech) {
      mesVencAtual = mesFech + 1;
      anoVencAtual = anoFech + Math.floor(mesVencAtual / 12);
      mesVencAtual = mesVencAtual % 12;
    } else {
      mesVencAtual = mesFech;
      anoVencAtual = anoFech;
    }

    // Próxima Fatura (+1 mês)
    let mesVencProx = mesVencAtual + 1;
    let anoVencProx = anoVencAtual + Math.floor(mesVencProx / 12);
    mesVencProx = mesVencProx % 12;

    const nomesMeses = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'];
    const fmt = (ano, mes, dia) => {
      const dStr = String(dia).padStart(2, '0');
      const mStr = String(mes + 1).padStart(2, '0');
      return `${dStr}/${mStr}/${ano}`;
    };

    return {
      faturaAtualNome: `${nomesMeses[mesVencAtual]}/${anoVencAtual}`,
      vencAtualStr: fmt(anoVencAtual, mesVencAtual, diaVenc),
      diaFechamentoStr: fmt(anoFech, mesFech, diaFech),
      faturaProxNome: `${nomesMeses[mesVencProx]}/${anoVencProx}`,
      vencProxStr: fmt(anoVencProx, mesVencProx, diaVenc)
    };
  }

  function atualizarOpcoesFaturasCartao() {
    const sel = document.getElementById('despesa-cartao-id');
    const inputData = document.getElementById('despesa-cartao-data');
    if (!sel || !sel.selectedOptions || !sel.selectedOptions[0]) return;
    const opt = sel.selectedOptions[0];
    const diaFech = parseInt(opt.dataset.fechamento || '1', 10);
    const diaVenc = parseInt(opt.dataset.vencimento || '7', 10);
    const dataCompra = inputData ? inputData.value : '';

    const calcs = calcularCicloFaturasCartaoJS(diaFech, diaVenc, dataCompra);

    const lblAtual = document.getElementById('label-fatura-atual-venc');
    const lblProx = document.getElementById('label-fatura-proxima-venc');
    if (lblAtual) lblAtual.textContent = `Vencimento: ${calcs.vencAtualStr} (Fecha em: ${calcs.diaFechamentoStr})`;
    if (lblProx) lblProx.textContent = `Vencimento: ${calcs.vencProxStr}`;
  }

  // ==========================================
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
    partes[0] = partes[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    return 'R$ ' + partes.join(',');
  }

  function parseMoedaBR(val) {
    if (!val && val !== 0) return 0.0;
    if (typeof val === 'number') return val;
    const digitos = String(val).replace(/\D/g, '');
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
    let digitos = input.value.replace(/\D/g, '');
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
    
    // Define valores com máscara monetária formatada e total consolidado
    let vTotal = parseFloat(item.valor || 0);
    let vJuros = parseFloat(item.juros || 0);
    let vBase = vTotal;

    if (vJuros > 0 && vTotal > vJuros && Math.abs(vTotal - 570.0) > 0.01) {
      vBase = Math.round((vTotal - vJuros) * 100) / 100;
    } else if (vJuros > 0 && Math.abs(vTotal - 570.0) <= 0.01) {
      vBase = 570.0;
      vTotal = Math.round((vBase + vJuros) * 100) / 100;
    } else {
      vTotal = Math.round((vBase + vJuros) * 100) / 100;
    }

    setValorMoeda(document.getElementById('edit-compra-valor'), vBase);
    setValorMoeda(document.getElementById('edit-compra-juros'), vJuros);
    setValorMoeda(document.getElementById('edit-compra-total-fatura'), vTotal);
    atualizarPreviaFaturaDrawer();

    const chkRec = document.getElementById('edit-compra-creditar-receita');
    if (chkRec) {
      chkRec.checked = false;
      aoAlternarCreditoReceitaDrawer();
    }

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
    drawer.style.opacity = '1';
    panel.classList.remove('translate-x-full');
    panel.classList.add('translate-x-0');
    panel.style.transform = 'translateX(0)';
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

  let ultimoCampoEditAlterado = 'base';

  function aoDigitarEditValorBase(input) {
    const vBase = aplicarMascaraMoeda(input);
    const inputJuros = document.getElementById('edit-compra-juros');
    const inputTotal = document.getElementById('edit-compra-total-fatura');
    if (ultimoCampoEditAlterado === 'total') {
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
    atualizarPreviaFaturaDrawer();
  }

  function aoDigitarEditJuros(input) {
    ultimoCampoEditAlterado = 'juros';
    const vJuros = aplicarMascaraMoeda(input);
    const inputBase = document.getElementById('edit-compra-valor');
    const inputTotal = document.getElementById('edit-compra-total-fatura');
    const vBase = parseMoedaBR(inputBase.value);
    const total = arredondar2(vBase + vJuros);
    setValorMoeda(inputTotal, total);
    atualizarPreviaFaturaDrawer();
  }

  function aoDigitarEditTotalFatura(input) {
    ultimoCampoEditAlterado = 'total';
    const total = aplicarMascaraMoeda(input);
    const inputBase = document.getElementById('edit-compra-valor');
    const inputJuros = document.getElementById('edit-compra-juros');
    const vBase = parseMoedaBR(inputBase.value);
    if (vBase > 0) {
      const vJuros = Math.max(0, arredondar2(total - vBase));
      setValorMoeda(inputJuros, vJuros);
    } else if (total > 0) {
      setValorMoeda(inputBase, total);
      setValorMoeda(inputJuros, 0);
    }
    atualizarPreviaFaturaDrawer();
  }

  function atualizarPreviaFaturaDrawer() {
    const inputBase = document.getElementById('edit-compra-valor');
    const inputJuros = document.getElementById('edit-compra-juros');
    const badgeTotal = document.getElementById('drawer-total-fatura-badge');
    const badgeDetalhe = document.getElementById('drawer-detalhe-juros-fatura-badge');

    const vBase = inputBase ? parseMoedaBR(inputBase.value) : 0;
    const vJuros = inputJuros ? parseMoedaBR(inputJuros.value) : 0;
    const total = arredondar2(vBase + vJuros);

    if (badgeTotal) badgeTotal.textContent = formatarMoedaBR(total);
    if (badgeDetalhe) {
      badgeDetalhe.textContent = `Líquido ${formatarMoedaBR(vBase)} + Juros ${formatarMoedaBR(vJuros)}`;
    }
  }

  function aoAlternarCreditoReceitaDrawer() {
    const chk = document.getElementById('edit-compra-creditar-receita');
    const bloco = document.getElementById('bloco-credito-receita-drawer');
    const inputDescRec = document.getElementById('edit-compra-desc-receita');
    const inputDesc = document.getElementById('edit-compra-desc');

    if (chk && chk.checked) {
      if (bloco) bloco.classList.remove('hidden');
      if (inputDescRec && !inputDescRec.value) {
        const descAtual = inputDesc ? inputDesc.value.trim() : '';
        inputDescRec.value = `Empréstimo Pix Cartão - ${descAtual || 'Cartão Inter'}`;
      }
    } else if (bloco) {
      bloco.classList.add('hidden');
    }
  }

  async function salvarEdicaoCompraCartao(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-salvar-drawer-compra');
    btn.disabled = true;
    btn.innerHTML = '<span>⏳</span> Salvando...';

    const id = document.getElementById('edit-compra-id').value;
    const descricao = document.getElementById('edit-compra-desc').value.trim();
    const valorBase = parseMoedaBR(document.getElementById('edit-compra-valor').value);
    const juros = parseMoedaBR(document.getElementById('edit-compra-juros').value);
    const totalFatura = parseMoedaBR(document.getElementById('edit-compra-total-fatura').value);
    const dataCompra = document.getElementById('edit-compra-data-compra').value;
    const dataVenc = document.getElementById('edit-compra-data').value;
    const categoria = document.getElementById('edit-compra-categoria').value;
    const subcategoria = document.getElementById('edit-compra-subcategoria') ? document.getElementById('edit-compra-subcategoria').value.trim() : '';
    const titular = document.getElementById('edit-compra-titular').value;

    const chkCreditar = document.getElementById('edit-compra-creditar-receita');
    const creditarReceita = chkCreditar && chkCreditar.checked;
    const contaDestinoId = creditarReceita ? document.getElementById('edit-compra-conta-destino').value : null;
    const categoriaReceita = creditarReceita ? document.getElementById('edit-compra-categoria-receita').value : null;
    const descReceita = creditarReceita ? document.getElementById('edit-compra-desc-receita').value.trim() : null;

    try {
      const resp = await fetch(`/api/cartoes/compras/${id}/editar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id,
          descricao,
          valor: valorBase,
          valor_base: valorBase,
          juros: juros,
          total_fatura: totalFatura,
          creditar_receita: creditarReceita ? 1 : 0,
          conta_destino_id: contaDestinoId,
          categoria_receita: categoriaReceita,
          descricao_receita: descReceita,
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
  }

  function excluirCompraDoDrawer() {
    if (!itemCompraAtivoDrawer) return;
    const isParcelado = !!(itemCompraAtivoDrawer.total_parcelas_compra && itemCompraAtivoDrawer.total_parcelas_compra > 1);
    excluirCompraCartao(itemCompraAtivoDrawer.id, itemCompraAtivoDrawer.descricao_limpa || itemCompraAtivoDrawer.descricao, isParcelado ? 1 : 0);
  }

  async function excluirCompraCartao(id, descricao, isParcelado) {
    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    let excluirFuturas = false;
    if (isParcelado) {
      const respPrompt = confirm(`A compra "${descricao}" é parcelada.\n\nClique em [OK] para excluir esta e TODAS as parcelas futuras.\nOu clique em [Cancelar] para manter as demais.`);
      excluirFuturas = respPrompt;
      if (!respPrompt) {
        const confirmarSoEssa = confirm(`Deseja realmente excluir APENAS esta parcela da compra "${descricao}"?`);
        if (!confirmarSoEssa) return;
      }
    } else {
      if (!confirm(`Deseja realmente excluir a compra "${descricao}" da fatura?`)) {
        return;
      }
    }

    try {
      const resp = await fetch(`/api/cartoes/compras/${id}/excluir`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, excluir_futuras: excluirFuturas })
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.reload();
      } else {
        alert(res.erro || 'Erro ao excluir compra do cartão.');
      }
    } catch (err) {
      alert('Erro de conexão ao excluir compra.');
    }
  }

  // Pagar Fatura do Cartão via Modal Unificado com suporte a Juros/Desconto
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
  }

  // Suporte a visualização/screenshot automatizado de demonstração
  window.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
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
      const compras = {{ (cartao_ativo.compras if (cartao_ativo and cartao_ativo.compras) else []) | tojson }};
      const itemEmp = compras.find(it => it.id === 2725) || compras[0];
      if (itemEmp) {
        abrirDrawerEditarCompraDoItem(itemEmp);
        const drawer = document.getElementById('drawer-editar-compra');
        const panel = document.getElementById('drawer-panel');
        if (drawer) {
          drawer.style.opacity = '1';
          drawer.style.pointerEvents = 'auto';
        }
        if (panel) {
          panel.style.transform = 'none';
          panel.style.transition = 'none';
        }
        const chkRec = document.getElementById('edit-compra-creditar-receita');
        if (chkRec) {
          chkRec.checked = true;
          aoAlternarCreditoReceitaDrawer();
        }
      }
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
  });
