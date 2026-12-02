
  const MAPA_SUBCATEGORIAS = {"Alimentação": ["Supermercado", "Padaria", "Feira/Sacolão", "Almoço/Marmitex", "Lanche", "Restaurante"], "Transporte": ["Combustível", "Transporte Fernanda/Escola", "Manutenção", "Estacionamento", "Taxa Operação"], "Moradia/Contas": ["Energia/CEMIG", "Telefone/Internet/Claro", "Assinaturas/Google One", "Água/Copasa", "PagaLeve", "Acordo BV", "Outros"], "Pessoal": ["Doces/Mimos", "Saúde/Farmácia", "PagaLeve", "Barbearia/Cuidados", "Outros"], "Saúde": ["Saúde/Farmácia", "Medicamentos", "Consultas/Exames"], "Combustível": ["Etanol", "Gasolina", "GNV"], "Transferência": ["Dívida Cartão PicPay", "Transferência Entre Contas", "Aporte Cofrinho"], "99 Produção": ["Corridas Online (99Pay)", "Corridas Dinheiro/Pix", "Bônus / Incentivos"], "Salário": ["Salário Mensal", "Adiantamento / Vale", "Renda Extra"]};

  function atualizarSubcategorias(subcatSelecionada = '') {
    const selCat = document.getElementById('input-categoria');
    const selSub = document.getElementById('subcategoria');
    if (!selCat || !selSub) return;

    const cat = selCat.value;
    const opcoes = MAPA_SUBCATEGORIAS[cat] || ['Outros'];

    selSub.innerHTML = '';
    opcoes.forEach(sub => {
      const opt = document.createElement('option');
      opt.value = sub;
      opt.textContent = sub;
      if (subcatSelecionada && sub.toLowerCase() === subcatSelecionada.toLowerCase()) {
        opt.selected = true;
      }
      selSub.appendChild(opt);
    });

    // Caso a subcategoria salva não esteja na lista padrão, preserva-a como opção
    if (subcatSelecionada && !opcoes.some(s => s.toLowerCase() === subcatSelecionada.toLowerCase())) {
      const optExtra = document.createElement('option');
      optExtra.value = subcatSelecionada;
      optExtra.textContent = subcatSelecionada;
      optExtra.selected = true;
      selSub.appendChild(optExtra);
    }
  }
  let filtroTipoAtual = 'todos';
  let filtroStatusAtual = '' || 'todos';

  function setFiltroTipo(tipo) {
    filtroTipoAtual = tipo;
    filtroStatusAtual = 'todos';
    atualizarBotoesFiltro();
    filtrarTabela();
  }

  function setFiltroStatus(status) {
    filtroStatusAtual = status;
    filtroTipoAtual = 'todos';
    atualizarBotoesFiltro();
    filtrarTabela();
  }

  function setFiltroPagaLeve() {
    filtroStatusAtual = 'pagaleve';
    filtroTipoAtual = 'todos';
    atualizarBotoesFiltro();
    filtrarTabela();
  }

  function alternarNovaCategoriaLancamento() {
    const sel = document.getElementById('input-categoria');
    const inp = document.getElementById('input-categoria-custom');
    const btn = document.getElementById('btn-toggle-nova-cat');
    if (inp.classList.contains('hidden')) {
      inp.classList.remove('hidden');
      inp.focus();
      btn.textContent = '✕ Lista';
    } else {
      inp.classList.add('hidden');
      inp.value = '';
      btn.textContent = '+ Nova';
    }
  }

  function alternarNovaSubcategoriaLancamento() {
    const sel = document.getElementById('subcategoria');
    const inp = document.getElementById('input-subcategoria-custom');
    const btn = document.getElementById('btn-toggle-nova-subcat');
    if (inp.classList.contains('hidden')) {
      inp.classList.remove('hidden');
      inp.focus();
      btn.textContent = '✕ Lista';
    } else {
      inp.classList.add('hidden');
      inp.value = '';
      btn.textContent = '+ Nova';
    }
  }

  function verContasAtrasadas() {
    setFiltroStatus('atrasadas');
    const tab = document.getElementById('tabela-transacoes');
    if (tab) {
      tab.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  function atualizarBotoesFiltro() {
    document.querySelectorAll('.btn-filtro').forEach(b => {
      b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5 transition';
    });

    if (filtroTipoAtual === 'despesa') {
      const b = document.getElementById('btn-filtro-despesa');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-rose-500/20 text-rose-600 dark:text-rose-400 border border-rose-500/30 flex items-center gap-1.5 shadow-sm';
    } else if (filtroTipoAtual === 'receita') {
      const b = document.getElementById('btn-filtro-receita');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5 shadow-sm';
    } else if (filtroStatusAtual === 'pendente') {
      const b = document.getElementById('btn-filtro-pendente');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-amber-500/20 text-amber-600 dark:text-amber-400 border border-amber-500/30 flex items-center gap-1.5 shadow-sm';
    } else if (filtroStatusAtual === 'pago') {
      const b = document.getElementById('btn-filtro-pago');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5 shadow-sm';
    } else if (filtroStatusAtual === 'pagaleve') {
      const b = document.getElementById('btn-filtro-pagaleve');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-bold bg-purple-500/25 text-purple-600 dark:text-purple-300 border border-purple-500/40 shadow-sm flex items-center gap-1.5';
    } else if (filtroStatusAtual === 'atrasadas') {
      const b = document.getElementById('btn-filtro-atrasadas');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-bold bg-amber-500/25 text-amber-600 dark:text-amber-300 border border-amber-500/40 shadow-sm flex items-center gap-1.5';
    } else {
      const b = document.getElementById('btn-filtro-todos');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5 shadow-sm';
    }
  }

  let ordemAtual = 'crescente' || 'crescente';

  function navegarPeriodoComOrdem(periodo) {
    if (!periodo) return;
    window.location.href = `/lancamentos?periodo=${encodeURIComponent(periodo)}${ordemAtual ? '&ordem=' + encodeURIComponent(ordemAtual) : ''}`;
  }

  function atualizarBotoesOrdemUI(ordem) {
    const btnCrescente = document.getElementById('btn-ordem-crescente');
    const btnDecrescente = document.getElementById('btn-ordem-decrescente');
    
    const classeAtiva = 'bg-white dark:bg-slate-900 text-emerald-600 dark:text-emerald-400 border-slate-300/80 dark:border-slate-700 shadow-2xs';
    const classeInativa = 'bg-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border-transparent';

    if (ordem === 'crescente') {
      if (btnCrescente) {
        btnCrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeAtiva}`;
      }
      if (btnDecrescente) {
        btnDecrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeInativa}`;
      }
    } else {
      if (btnCrescente) {
        btnCrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeInativa}`;
      }
      if (btnDecrescente) {
        btnDecrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeAtiva}`;
      }
    }
  }

  function alterarOrdenacao(novaOrdem) {
    ordemAtual = (novaOrdem === 'decrescente') ? 'decrescente' : 'crescente';
    try {
      localStorage.setItem('oikos_ordem_lancamentos', ordemAtual);
    } catch (e) {}
    
    atualizarBotoesOrdemUI(ordemAtual);

    // Reordenar os elementos do DOM preservando agrupamentos
    reordenarTabelaDOM(ordemAtual);

    // Atualizar URL sem recarregar a tela preservando parâmetros existentes
    try {
      const url = new URL(window.location.href);
      url.searchParams.set('ordem', ordemAtual);
      window.history.replaceState({}, '', url.toString());
    } catch (e) {}

    // Preservar busca e filtros ativos
    filtrarTabela();
  }

  function reordenarTabelaDOM(ordem) {
    const tbody = document.querySelector('#tabela-transacoes tbody');
    if (!tbody) return;

    // Selecionar as linhas de transações do mês (data-mes-passado="0")
    const linhasMes = Array.from(tbody.querySelectorAll('tr.linha-transacao[data-mes-passado="0"]'));
    if (linhasMes.length === 0) return;

    // Criar blocos atômicos: cada linha principal emparelhada com sua respectiva linha de detalhe se houver
    const blocos = [];
    linhasMes.forEach(linha => {
      const grupoId = linha.getAttribute('data-grupo-id');
      let linhaFilha = null;
      if (grupoId) {
        linhaFilha = document.getElementById(`detalhes-${grupoId}`);
      }
      const dataIso = linha.getAttribute('data-data-iso') || '';
      const isGrupo = linha.getAttribute('data-is-grupo') === '1' ? 0 : 1;
      const idNum = parseInt(linha.getAttribute('data-id') || '0', 10);
      const texto = linha.getAttribute('data-texto') || '';

      blocos.push({
        linhaPrincipal: linha,
        linhaFilha: linhaFilha,
        dataIso: dataIso,
        isGrupo: isGrupo,
        idNum: idNum,
        texto: texto
      });
    });

    // Ordenar os blocos pela data completa ISO YYYY-MM-DD
    blocos.sort((a, b) => {
      if (a.dataIso !== b.dataIso) {
        if (ordem === 'crescente') {
          return a.dataIso.localeCompare(b.dataIso);
        } else {
          return b.dataIso.localeCompare(a.dataIso);
        }
      }
      // Desempate estável determinístico: grupos primeiro, depois por ID
      if (a.isGrupo !== b.isGrupo) {
        return a.isGrupo - b.isGrupo;
      }
      if (a.idNum !== b.idNum) {
        return (ordem === 'crescente') ? (a.idNum - b.idNum) : (b.idNum - a.idNum);
      }
      return a.texto.localeCompare(b.texto);
    });

    // Reanexar no tbody mantendo integridade perfeita dos pares pai/filho
    blocos.forEach(b => {
      tbody.appendChild(b.linhaPrincipal);
      if (b.linhaFilha) {
        tbody.appendChild(b.linhaFilha);
      }
    });
  }

  function toggleDetalhesGrupo(grupoId) {
    const el = document.getElementById(`detalhes-${grupoId}`);
    const seta = document.getElementById(`seta-${grupoId}`);
    if (el) {
      const oculto = el.classList.contains('hidden');
      if (oculto) {
        el.classList.remove('hidden');
        if (seta) {
          seta.classList.add('rotate-180');
          seta.setAttribute('aria-expanded', 'true');
        }
      } else {
        el.classList.add('hidden');
        if (seta) {
          seta.classList.remove('rotate-180');
          seta.setAttribute('aria-expanded', 'false');
        }
      }
    }
  }

  async function baixarGrupo(grupoId, ids, desc, val) {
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
    }

    const btn = document.getElementById(`btn-acao-grupo-${grupoId}`);
    if (btn) {
      btn.disabled = true;
      btn.classList.add('opacity-50');
    }

    try {
      const res = await fetch('/api/grupo/baixar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transacao_ids: ids })
      });
      const data = await res.json();
      if (data.sucesso) {
        showToast('Baixa de Grupo Concluída!', data.mensagem);
        setTimeout(() => window.location.reload(), 600);
      } else {
        showToast('Erro ao Baixar Grupo', data.erro || 'Falha na operação', true);
        if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
    }
  }

  async function desfazerGrupo(grupoId, ids, desc, val) {
    if (!ids || ids.length === 0) return;
    const msg = `Deseja desfazer o pagamento de todos os ${ids.length} itens de "${desc}" (${val}) e retornar para pendente?`;
    if (!confirm(msg)) return;

    const btn = document.getElementById(`btn-acao-grupo-${grupoId}`);
    if (btn) {
      btn.disabled = true;
      btn.classList.add('opacity-50');
    }

    try {
      const res = await fetch('/api/grupo/desfazer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transacao_ids: ids, motivo: `Reversão em grupo de ${desc}` })
      });
      const data = await res.json();
      if (data.sucesso) {
        showToast('Pagamentos do Grupo Desfeitos!', data.mensagem);
        setTimeout(() => window.location.reload(), 600);
      } else {
        showToast('Erro ao Desfazer Grupo', data.erro || 'Falha na operação', true);
        if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
    }
  }

  function filtrarTabela() {
    const termo = document.getElementById('filtro-busca').value.toLowerCase().trim();
    const linhas = document.querySelectorAll('.linha-transacao');
    let visiveis = 0;

    linhas.forEach(linha => {
      const texto = linha.getAttribute('data-texto') || '';
      const tipo = linha.getAttribute('data-tipo') || '';
      const statusPago = linha.getAttribute('data-pago') || '0';
      const pago = (statusPago === '1');
      const ehAtrasada = linha.getAttribute('data-atrasada') === '1';
      const ehMesPassado = linha.getAttribute('data-mes-passado') === '1';
      const grupoId = linha.getAttribute('data-grupo-id');

      let atendeBusca = termo === '' || texto.includes(termo);
      let atendeFiltro = false;

      if (filtroStatusAtual === 'atrasadas') {
        atendeFiltro = ehAtrasada;
      } else if (filtroStatusAtual === 'pagaleve') {
        const isPl = linha.getAttribute('data-is-pagaleve') === '1';
        atendeFiltro = isPl;
      } else {
        if (ehMesPassado) {
          atendeFiltro = false;
        } else {
          let atendeTipo = (filtroTipoAtual === 'todos' || tipo === filtroTipoAtual);
          let atendeStatus = (filtroStatusAtual === 'todos' || 
                             (filtroStatusAtual === 'pago' && (pago || statusPago === 'paga')) || 
                             (filtroStatusAtual === 'pendente' && (!pago || statusPago === 'parcial')));
          atendeFiltro = atendeTipo && atendeStatus;
        }
      }

      if (atendeBusca && atendeFiltro) {
        linha.style.display = '';
        visiveis++;
      } else {
        linha.style.display = 'none';
        // Se a linha for ocultada, fechar e ocultar detalhes colapsados correspondentes
        if (grupoId) {
          const elDet = document.getElementById(`detalhes-${grupoId}`);
          if (elDet) elDet.classList.add('hidden');
          const seta = document.getElementById(`seta-${grupoId}`);
          if (seta) {
            seta.classList.remove('rotate-180');
            seta.setAttribute('aria-expanded', 'false');
          }
        }
      }
    });

    const msgVazio = document.getElementById('msg-sem-lancamentos');
    if (msgVazio) {
      if (visiveis === 0) {
        msgVazio.classList.remove('hidden');
        if (filtroStatusAtual === 'atrasadas') {
          msgVazio.textContent = 'Nenhuma conta atrasada encontrada.';
        } else {
          msgVazio.textContent = 'Nenhum lançamento encontrado para os filtros selecionados.';
        }
      } else {
        msgVazio.classList.add('hidden');
      }
    }
  }

// =========================================================================
  // GAVETA LATERAL (DRAWER) DE DETALHES & EDIÇÃO DE LANÇAMENTOS
  // =========================================================================
  function parseMoedaFloat(val) {
    if (!val) return 0;
    if (typeof val === 'number') return val;
    const limpo = String(val).replace(/[^0-9,-]+/g, '').replace(',', '.');
    return parseFloat(limpo) || 0;
  }

  function formatarValorMoeda(val) {
    const num = (typeof val === 'number') ? val : parseMoedaFloat(val);
    return 'R$ ' + num.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function aplicarMascaraMoeda(input) {
    let v = input.value.replace(/\D/g, '');
    if (!v) {
      input.value = '';
      return;
    }
    v = (parseInt(v, 10) / 100).toFixed(2) + '';
    v = v.replace('.', ',');
    v = v.replace(/(\d)(?=(\d{3})+(?!\d))/g, '$1.');
    input.value = 'R$ ' + v;
  }

  let lancamentoAtivoDrawer = null;

  function abrirGavetaEditarLancamentoDireto(id) {
    console.log('[DRAWER] abrirGavetaEditarLancamentoDireto chamado para id:', id);
    fecharTodosMenusAcoes();
    const trigger = document.getElementById('btn-edit-trigger-' + id);
    const tr = document.getElementById('linha-tr-' + id);

    let dataObj = {};
    if (trigger) {
      dataObj = {
        id: trigger.getAttribute('data-id') || id,
        data: trigger.getAttribute('data-data') || '',
        tipo: trigger.getAttribute('data-tipo') || 'despesa',
        valor: parseFloat(trigger.getAttribute('data-valor') || '0'),
        descricao: trigger.getAttribute('data-descricao') || '',
        categoria: trigger.getAttribute('data-categoria') || 'Alimentação',
        subcategoria: trigger.getAttribute('data-subcategoria') || '',
        conta: trigger.getAttribute('data-conta') || 'Mercado Pago',
        pago: trigger.getAttribute('data-pago') === '1',
        juros: parseFloat(trigger.getAttribute('data-juros') || '0'),
        desconto: parseFloat(trigger.getAttribute('data-desconto') || '0'),
        motivo: trigger.getAttribute('data-motivo') || '',
        grupo_parcelamento: trigger.getAttribute('data-grupo-parcelamento') || '',
        titular: trigger.getAttribute('data-titular') || 'Carlos',
        ref_externa: trigger.getAttribute('data-ref-externa') || ''
      };
    } else if (tr) {
      dataObj = {
        id: tr.getAttribute('data-id') || id,
        data: tr.getAttribute('data-data-iso') || '',
        tipo: tr.getAttribute('data-tipo') || 'despesa',
        valor: parseFloat(tr.getAttribute('data-valor') || '0'),
        conta: tr.getAttribute('data-conta') || 'Mercado Pago',
        pago: tr.getAttribute('data-pago') === '1',
        ref_externa: tr.getAttribute('data-ref-externa') || ''
      };
    } else {
      dataObj = { id: id };
    }

    lancamentoAtivoDrawer = dataObj;

    document.getElementById('drawer-lanc-id').value = dataObj.id;
    document.getElementById('drawer-lanc-descricao').value = dataObj.descricao || '';

    let dataFinal = dataObj.data;
    if (dataObj.ref_externa && dataObj.ref_externa.includes('data_compra:')) {
      try {
        dataFinal = dataObj.ref_externa.split('data_compra:')[1].trim().split(' ')[0].substring(0, 10);
      } catch(e) {}
    }
    document.getElementById('drawer-lanc-data').value = dataFinal || new Date().toISOString().substring(0, 10);

    if (dataObj.tipo === 'receita') {
      document.getElementById('drawer-tipo-receita').checked = true;
    } else {
      document.getElementById('drawer-tipo-despesa').checked = true;
    }

    const valBase = (dataObj.valor - (dataObj.juros || 0) + (dataObj.desconto || 0) > 0) ? (dataObj.valor - (dataObj.juros || 0) + (dataObj.desconto || 0)) : dataObj.valor;
    document.getElementById('drawer-lanc-valor').value = valBase > 0 ? formatarValorMoeda(valBase) : '';
    document.getElementById('drawer-lanc-juros').value = (dataObj.juros || 0) > 0 ? formatarValorMoeda(dataObj.juros) : '';
    document.getElementById('drawer-lanc-desconto').value = (dataObj.desconto || 0) > 0 ? formatarValorMoeda(dataObj.desconto) : '';
    document.getElementById('drawer-lanc-motivo-ajuste').value = dataObj.motivo || '';

    popularCategoriasDrawer(dataObj.categoria || 'Alimentação', dataObj.subcategoria || '');

    const selConta = document.getElementById('drawer-lanc-conta');
    if (selConta) {
      let contaFound = false;
      for (let i = 0; i < selConta.options.length; i++) {
        if (selConta.options[i].value.toLowerCase().trim() === (dataObj.conta || '').toLowerCase().trim()) {
          selConta.selectedIndex = i;
          contaFound = true;
          break;
        }
      }
      if (!contaFound && dataObj.conta) {
        const opt = document.createElement('option');
        opt.value = dataObj.conta;
        opt.textContent = dataObj.conta;
        selConta.appendChild(opt);
        selConta.value = dataObj.conta;
      }
      aoMudarContaDrawerLancamento(selConta.value);
    }

    let resp = (dataObj.titular || 'Carlos').trim();
    if (resp.toLowerCase() === 'aparecida') resp = 'Família';
    if (!resp || resp.toLowerCase() === 'a confirmar') resp = 'Carlos';
    definirResponsavelDrawerLancamento(resp);

    document.getElementById('drawer-lanc-pago').checked = Boolean(dataObj.pago);

    const grp = dataObj.grupo_parcelamento || '';
    const RECORRENCIAS_PADRAO = ['copasa', 'cemig', 'youcine', 'wellhub', 'audible', 'claro', 'pós-graduação', 'pos-graduacao', 'internet'];
    const descLower = (dataObj.descricao || '').toLowerCase();
    const ehRecorrente = Boolean(
      (grp && (grp.startsWith('fixa_') || grp.includes('recorrente') || grp.startsWith('parc_'))) ||
      RECORRENCIAS_PADRAO.some(term => descLower.includes(term))
    );

    const chkRecorr = document.getElementById('drawer-lanc-recorrente');
    chkRecorr.checked = ehRecorrente;
    aoAlternarRecorrenciaDrawer();

    if (ehRecorrente) {
      if (grp.startsWith('parc_')) {
        document.getElementById('drawer-termino-parcelado').checked = true;
      } else {
        document.getElementById('drawer-termino-fixo').checked = true;
      }
      aoMudarTipoTerminoDrawer();

      const blocoEscopo = document.getElementById('bloco-escopo-recorrencia-drawer');
      if (blocoEscopo) {
        blocoEscopo.classList.toggle('hidden', !grp);
      }
    }

    calcularTotalFinalDrawerLancamento();

    const drawer = document.getElementById('drawer-editar-lancamento');
    const panel = document.getElementById('drawer-lanc-panel');
    drawer.classList.remove('pointer-events-none', 'opacity-0');
    drawer.classList.add('pointer-events-auto', 'opacity-100');
    panel.classList.remove('translate-x-full');
    panel.classList.add('translate-x-0');
    drawer.setAttribute('aria-hidden', 'false');

    setTimeout(() => {
      document.getElementById('drawer-lanc-descricao').focus();
    }, 100);
  }

  function fecharDrawerEditarLancamento() {
    const drawer = document.getElementById('drawer-editar-lancamento');
    const panel = document.getElementById('drawer-lanc-panel');
    if (!drawer || !panel) return;
    panel.classList.remove('translate-x-0');
    panel.classList.add('translate-x-full');
    drawer.classList.remove('opacity-100');
    drawer.classList.add('opacity-0');
    drawer.setAttribute('aria-hidden', 'true');
    setTimeout(() => {
      drawer.classList.remove('pointer-events-auto');
      drawer.classList.add('pointer-events-none');
    }, 300);
  }

  function aoClicarLinhaLancamento(event, transacaoId) {
    if (event.target.closest('button, a, input, select, .dropdown-acoes-menu, .menu-dropdown-conteudo')) {
      return;
    }
    abrirGavetaEditarLancamentoDireto(transacaoId);
  }

  function definirResponsavelDrawerLancamento(resp) {
    const input = document.getElementById('drawer-lanc-responsavel');
    if (input) input.value = resp;
    document.querySelectorAll('.btn-resp-drawer').forEach(b => {
      const r = b.getAttribute('data-resp');
      if (r === resp) {
        b.className = 'btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border-emerald-600 shadow-sm';
      } else {
        b.className = 'btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800';
      }
    });
  }

  function aoMudarContaDrawerLancamento(contaValor) {
    const sel = document.getElementById('drawer-lanc-conta');
    const selectedOpt = sel.options[sel.selectedIndex];
    const tipo = selectedOpt ? selectedOpt.getAttribute('data-tipo') : '';
    const isCartao = (tipo === 'cartao') || contaValor.toLowerCase().includes('cart') || contaValor.toLowerCase().includes('inter');

    const avisoCartao = document.getElementById('drawer-aviso-migracao-cartao');
    const avisoConta = document.getElementById('drawer-aviso-conta-bancaria');
    const lblData = document.getElementById('label-drawer-data');

    if (isCartao) {
      if (avisoCartao) avisoCartao.classList.remove('hidden');
      if (avisoConta) avisoConta.classList.add('hidden');
      if (lblData) lblData.textContent = 'Data da Compra *';
    } else {
      if (avisoCartao) avisoCartao.classList.add('hidden');
      if (avisoConta) avisoConta.classList.remove('hidden');
      if (lblData) lblData.textContent = 'Data de Vencimento / Realização *';
    }
  }

  function aoAlternarRecorrenciaDrawer() {
    const chk = document.getElementById('drawer-lanc-recorrente');
    const bloco = document.getElementById('bloco-opcoes-recorrencia-drawer');
    if (bloco) {
      bloco.classList.toggle('hidden', !chk.checked);
    }
  }

  function aoMudarTipoTerminoDrawer() {
    const rParc = document.getElementById('drawer-termino-parcelado');
    const blocoQtd = document.getElementById('bloco-qtd-parcelas-drawer');
    if (blocoQtd) {
      blocoQtd.classList.toggle('hidden', !rParc.checked);
    }
  }

  function popularCategoriasDrawer(catSelecionada, subcatSelecionada) {
    const selCat = document.getElementById('drawer-lanc-categoria');
    if (!selCat) return;
    selCat.innerHTML = '';

    const categoriasKeys = Object.keys(MAPA_SUBCATEGORIAS || {});
    categoriasKeys.forEach(cat => {
      const opt = document.createElement('option');
      opt.value = cat;
      opt.textContent = cat;
      if (cat.toLowerCase() === (catSelecionada || '').toLowerCase()) {
        opt.selected = true;
      }
      selCat.appendChild(opt);
    });

    if (!Array.from(selCat.options).some(o => o.value.toLowerCase() === (catSelecionada || '').toLowerCase()) && catSelecionada) {
      const opt = document.createElement('option');
      opt.value = catSelecionada;
      opt.textContent = catSelecionada;
      opt.selected = true;
      selCat.appendChild(opt);
    }

    aoMudarCategoriaDrawer(selCat.value, subcatSelecionada);
  }

  function aoMudarCategoriaDrawer(cat, subcatPre) {
    const selSub = document.getElementById('drawer-lanc-subcategoria');
    if (!selSub) return;
    selSub.innerHTML = '';

    const subs = (MAPA_SUBCATEGORIAS && MAPA_SUBCATEGORIAS[cat]) ? MAPA_SUBCATEGORIAS[cat] : ['Geral'];
    subs.forEach(s => {
      const opt = document.createElement('option');
      opt.value = s;
      opt.textContent = s;
      if (subcatPre && s.toLowerCase() === subcatPre.toLowerCase()) {
        opt.selected = true;
      }
      selSub.appendChild(opt);
    });

    if (subcatPre && !subs.some(s => s.toLowerCase() === subcatPre.toLowerCase())) {
      const opt = document.createElement('option');
      opt.value = subcatPre;
      opt.textContent = subcatPre;
      opt.selected = true;
      selSub.appendChild(opt);
    }
  }

  function calcularTotalFinalDrawerLancamento() {
    const valBase = parseMoedaFloat(document.getElementById('drawer-lanc-valor').value);
    const juros = parseMoedaFloat(document.getElementById('drawer-lanc-juros').value);
    const desc = parseMoedaFloat(document.getElementById('drawer-lanc-desconto').value);
    const total = Math.max(0, valBase + juros - desc);
    const badge = document.getElementById('drawer-badge-valor-final');
    if (badge) {
      badge.textContent = 'Total: ' + formatarValorMoeda(total);
    }
  }

  async function salvarEdicaoLancamentoDrawer(event) {
    event.preventDefault();
    const btnSalvar = document.getElementById('btn-salvar-drawer-lanc');
    const txtOriginal = btnSalvar.innerHTML;
    btnSalvar.disabled = true;
    btnSalvar.innerHTML = '<span class="inline-block animate-spin mr-1">⏳</span> Salvando...';

    const id = document.getElementById('drawer-lanc-id').value;
    const tipo = document.querySelector('input[name="tipo"]:checked') ? document.querySelector('input[name="tipo"]:checked').value : 'despesa';
    const descricao = document.getElementById('drawer-lanc-descricao').value.trim();
    const data = document.getElementById('drawer-lanc-data').value;
    const valor = document.getElementById('drawer-lanc-valor').value;
    const juros = document.getElementById('drawer-lanc-juros').value;
    const desconto = document.getElementById('drawer-lanc-desconto').value;
    const motivo_ajuste = document.getElementById('drawer-lanc-motivo-ajuste').value;
    const categoria = document.getElementById('drawer-lanc-categoria').value;
    const subcategoria = document.getElementById('drawer-lanc-subcategoria').value;
    const conta = document.getElementById('drawer-lanc-conta').value;
    const responsavel = document.getElementById('drawer-lanc-responsavel').value;
    const pago = document.getElementById('drawer-lanc-pago').checked ? 1 : 0;
    const recorrente = document.getElementById('drawer-lanc-recorrente').checked ? 1 : 0;
    const frequencia = document.getElementById('drawer-lanc-frequencia').value;
    const tipo_termino = document.querySelector('input[name="tipo_termino"]:checked') ? document.querySelector('input[name="tipo_termino"]:checked').value : 'fixo';
    const total_parcelas = parseInt(document.getElementById('drawer-lanc-total-parcelas').value || '1', 10);
    const escopo_edicao = document.querySelector('input[name="escopo_edicao"]:checked') ? document.querySelector('input[name="escopo_edicao"]:checked').value : 'somente_esta';

    const payload = {
      id,
      tipo,
      descricao,
      data,
      valor,
      juros,
      desconto,
      motivo_ajuste,
      categoria,
      subcategoria,
      conta,
      responsavel,
      pago,
      recorrente,
      frequencia,
      tipo_termino,
      total_parcelas,
      escopo_edicao
    };

    try {
      const resp = await fetch(`/api/lancamentos/${id}/editar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        fecharDrawerEditarLancamento();
        if (typeof mostrarToast === 'function') {
          mostrarToast(res.mensagem || 'Lançamento atualizado com sucesso!', 'sucesso');
        }
        setTimeout(() => {
          window.location.reload();
        }, 300);
      } else {
        alert('Erro ao salvar: ' + (res.erro || res.detail || 'Falha ao atualizar lançamento.'));
        btnSalvar.disabled = false;
        btnSalvar.innerHTML = txtOriginal;
      }
    } catch(err) {
      alert('Erro de comunicação: ' + err.message);
      btnSalvar.disabled = false;
      btnSalvar.innerHTML = txtOriginal;
    }
  }

  function excluirLancamentoDoDrawer() {
    if (!lancamentoAtivoDrawer || !lancamentoAtivoDrawer.id) return;
    const desc = document.getElementById('drawer-lanc-descricao').value || 'Lançamento';
    fecharDrawerEditarLancamento();
    excluirLancamento(lancamentoAtivoDrawer.id, desc);
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      fecharDrawerEditarLancamento();
    }
  });

  // Baixa com Modal Unificado (Juros, Desconto e Total Dinâmico)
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
  async function baixarContaLegado(id, desc) {
    const btn = document.getElementById(`btn-acao-${id}`);
    if (btn) {
      btn.disabled = true;
      btn.classList.add('opacity-50');
    }

    try {
      const res = await fetch(`/api/baixa/${id}`, { method: 'POST' });
      const data = await res.json();

      if (data.sucesso) {
        // Exibe Toast temporário com opção de [Desfazer]
        showToast(
          'Baixa Concluída!', 
          data.mensagem, 
          false, 
          '↩️ Desfazer', 
          () => confirmarDesfazerPagamento(id, desc, data.valor_baixado ? 'R$ ' + Number(data.valor_baixado).toFixed(2) : '')
        );

        // Atualizar linha visualmente para PAGA
        const linha = document.getElementById(`linha-tr-${id}`);
        if (linha) {
          linha.setAttribute('data-pago', '1');
          linha.setAttribute('data-atrasada', '0');
          const tdStatus = linha.querySelector('.badge-status-pendente');
          if (tdStatus) {
            tdStatus.outerHTML = `<span class="badge-status-pago inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
              <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Pago
            </span>`;
          }
          if (btn) {
            btn.disabled = false;
            btn.classList.remove('opacity-50', 'bg-emerald-500/15', 'text-emerald-600', 'border-emerald-500/30', 'hover:bg-emerald-500');
            btn.classList.add('bg-amber-500/15', 'text-amber-600', 'dark:text-amber-400', 'border-amber-500/30', 'hover:bg-amber-500', 'hover:text-white');
            btn.title = 'Desfazer pagamento (reverter para pendente)';
            btn.setAttribute('aria-label', `Desfazer pagamento de ${desc}`);
            btn.onclick = () => confirmarDesfazerPagamento(id, desc, '');
            btn.innerHTML = `<svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>`;
          }

          // Atualizar opção no menu ⋯
          const menuContainer = document.getElementById(`item-menu-desfazer-container-${id}`);
          if (menuContainer) {
            menuContainer.innerHTML = `<button type="button"
                    onclick="fecharTodosMenusAcoes(); confirmarDesfazerPagamento(${id}, '${desc.replace(/'/g, "\\'")}', '')"
                    class="w-full flex items-center gap-2 px-3 py-2 text-amber-600 dark:text-amber-400 hover:bg-amber-50 dark:hover:bg-amber-950/40 transition">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
              <span>Desfazer Pagamento</span>
            </button>`;
          }
        }
      } else {
        showToast('Erro ao Baixar', data.erro || 'Falha na operação', true);
        if (btn) {
          btn.disabled = false;
          btn.classList.remove('opacity-50');
        }
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      if (btn) {
        btn.disabled = false;
        btn.classList.remove('opacity-50');
      }
    }
  }

  // Desfazer Pagamento ou Recebimento com Confirmação e Restauração de Linha
  async function confirmarDesfazerPagamento(id, desc, val, tipo) {
    const linha = document.getElementById(`linha-tr-${id}`);
    const tipoReal = tipo || (linha ? (linha.dataset.tipo || 'despesa') : 'despesa');
    const isReceita = (tipoReal === 'receita');
    const termoAcao = isReceita ? 'recebimento' : 'pagamento';
    const termoTitulo = isReceita ? 'Recebimento Desfeito!' : 'Pagamento Desfeito!';

    const msg = val ? `Deseja realmente desfazer o ${termoAcao} de "${desc}" (${val}) e retornar para pendente?` : `Deseja desfazer o ${termoAcao} de "${desc}" e retornar para pendente?`;
    if (!confirm(msg)) return;

    const btn = document.getElementById(`btn-acao-${id}`);
    if (btn) {
      btn.disabled = true;
      btn.classList.add('opacity-50');
    }

    try {
      const res = await fetch(`/api/pagamento/desfazer/${id}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ motivo: `Desfazer ${termoAcao} solicitado pelo usuário em Lançamentos` })
      });
      const data = await res.json();

      if (data.sucesso) {
        showToast(termoTitulo, data.mensagem);

        // Atualizar linha visualmente para PENDENTE / ATRASADA
        if (linha) {
          linha.setAttribute('data-pago', '0');
          const tdStatus = linha.querySelector('.badge-status-pago') || linha.querySelector('.badge-status-pendente');
          
          // Verificar se a data original já venceu (apenas para despesas)
          const dataVenc = data.data_vencimento || '';
          const hojeStr = new Date().toISOString().slice(0, 10);
          const ehAtrasada = !isReceita && dataVenc && dataVenc < hojeStr;

          if (ehAtrasada) {
            linha.setAttribute('data-atrasada', '1');
            if (tdStatus) {
              tdStatus.outerHTML = `<span class="badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/25">
                <span class="w-1.5 h-1.5 rounded-full bg-rose-500 animate-pulse"></span> Atrasada
              </span>`;
            }
          } else {
            linha.setAttribute('data-atrasada', '0');
            if (tdStatus) {
              tdStatus.outerHTML = `<span class="badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                <span class="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span> Pendente
              </span>`;
            }
          }

          if (btn) {
            btn.disabled = false;
            if (isReceita) {
              // Para receita pendente, ocultamos o botão primário ou definimos ação de receber
              btn.classList.add('hidden');
            } else {
              btn.classList.remove('opacity-50', 'bg-amber-500/15', 'text-amber-600', 'border-amber-500/30', 'hover:bg-amber-500');
              btn.classList.add('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30', 'hover:bg-emerald-500', 'hover:text-white');
              btn.title = 'Registrar pagamento';
              btn.setAttribute('aria-label', `Registrar pagamento de ${desc}`);
              btn.onclick = () => baixarConta(id, desc);
              btn.innerHTML = `<svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>`;
            }
          }

          // Atualizar opção no menu ⋯
          const menuContainer = document.getElementById(`item-menu-desfazer-container-${id}`);
          if (menuContainer) {
            if (isReceita) {
              menuContainer.innerHTML = '';
            } else {
              menuContainer.innerHTML = `<button type="button"
                      onclick="fecharTodosMenusAcoes(); baixarConta(${id}, '${desc.replace(/'/g, "\\'")}')"
                      class="w-full flex items-center gap-2 px-3 py-2 text-emerald-600 dark:text-emerald-400 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 transition">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                <span>Registrar Pagamento</span>
              </button>`;
            }
          }
        }
      } else {
        showToast('Erro ao Desfazer', data.erro || 'Falha na reversão', true);
        if (btn) {
          btn.disabled = false;
          btn.classList.remove('opacity-50');
        }
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      if (btn) {
        btn.disabled = false;
        btn.classList.remove('opacity-50');
      }
    }
  }

  // Excluir Lançamento com Confirmação
  async function excluirLancamento(id, desc) {
    if (!confirm(`Deseja realmente excluir o lançamento "${desc}"? Esta ação removerá o registro.`)) return;

    try {
      const res = await fetch('/contas/excluir', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transacao_id: id, escopo: 'pontual' })
      });
      const data = await res.json();
      if (data.sucesso) {
        showToast('Lançamento Excluído', data.mensagem);
        const linha = document.getElementById(`linha-tr-${id}`);
        if (linha) {
          linha.remove();
        }
      } else {
        showToast('Erro ao Excluir', data.erro || 'Falha na exclusão', true);
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
    }
  }

  // Modais
  function calcularValorFinalLancamento() {
    const valOriginal = parseValorMonetario(document.getElementById('input-valor')?.value);
    const juros = parseValorMonetario(document.getElementById('input-juros')?.value);
    const desconto = parseValorMonetario(document.getElementById('input-desconto')?.value);
    const valFinal = Math.max(0, valOriginal + juros - desconto);
    
    const badge = document.getElementById('badge-valor-final');
    if (badge) {
      const fmtFinal = valFinal.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      if (juros > 0 || desconto > 0) {
        badge.innerHTML = `<span class="text-emerald-500 font-extrabold">Final: R$ ${fmtFinal}</span>`;
      } else {
        badge.textContent = `Total Final: R$ ${fmtFinal}`;
      }
    }
    return valFinal;
  }

  function definirResponsavelLancamento(val) {
    const inputResp = document.getElementById('input-responsavel');
    const inputOutro = document.getElementById('input-responsavel-outro');
    const container = document.getElementById('grid-lanc-responsavel');
    const respClean = (val || 'Carlos').trim();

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

  function abrirModalLancamento() {
    document.getElementById('input-id').value = '';
    document.getElementById('input-grupo-parcelamento').value = '';
    document.getElementById('modal-lancamento-titulo').textContent = 'Novo Lançamento';
    document.getElementById('modal-lancamento-icone').textContent = '📝';
    document.getElementById('btn-submit-lancamento').textContent = 'Salvar Lançamento';
    document.getElementById('radio-tipo-despesa').checked = true;
    document.getElementById('input-data').value = '2026-11-07';
    document.getElementById('input-valor').value = '';
    document.getElementById('input-juros').value = '';
    document.getElementById('input-desconto').value = '';
    document.getElementById('input-motivo-ajuste').value = '';
    document.getElementById('input-descricao').value = '';
    document.getElementById('input-categoria').value = 'Alimentação';
    atualizarSubcategorias();
    document.getElementById('input-conta').value = 'Mercado Pago';
    document.getElementById('input-pago').checked = true;
    definirResponsavelLancamento('Carlos');

    // Reset de identificadores de recorrência e seções expansíveis
    const blocoRecorr = document.getElementById('bloco-identificacao-recorrencia');
    if (blocoRecorr) blocoRecorr.classList.add('hidden');
    const badgeAvulso = document.getElementById('badge-lancamento-avulso');
    if (badgeAvulso) badgeAvulso.classList.add('hidden');
    const rEscopo = document.getElementById('escopo-somente-esta');
    if (rEscopo) rEscopo.checked = true;

    const detalhesJuros = document.getElementById('detalhes-juros-descontos');
    if (detalhesJuros) detalhesJuros.open = false;

    calcularValorFinalLancamento();
    document.getElementById('modal-lancamento').classList.remove('hidden');
    document.getElementById('input-descricao').focus();
  }

  function abrirModalEditarLancamento(btn) {
    const id = btn.getAttribute('data-id') || '';
    const data = btn.getAttribute('data-data') || '2026-11-07';
    const tipo = btn.getAttribute('data-tipo') || 'despesa';
    const valor = parseFloat(btn.getAttribute('data-valor') || '0');
    const juros = parseFloat(btn.getAttribute('data-juros') || '0');
    const desconto = parseFloat(btn.getAttribute('data-desconto') || '0');
    const motivo = btn.getAttribute('data-motivo') || '';
    const descricao = btn.getAttribute('data-descricao') || '';
    let categoria = btn.getAttribute('data-categoria') || 'Alimentação';
    const subcategoria = btn.getAttribute('data-subcategoria') || '';
    const conta = btn.getAttribute('data-conta') || 'Mercado Pago';
    const pago = btn.getAttribute('data-pago') === '1';
    const grp = btn.getAttribute('data-grupo-parcelamento') || '';
    const statusRateio = btn.getAttribute('data-status-rateio') || '';

    document.getElementById('input-id').value = id;
    document.getElementById('input-grupo-parcelamento').value = grp;
    document.getElementById('modal-lancamento-titulo').textContent = 'Editar Lançamento';
    document.getElementById('modal-lancamento-icone').textContent = '✏️';
    document.getElementById('btn-submit-lancamento').textContent = 'Salvar Alterações';

    if (tipo === 'receita') {
      document.getElementById('radio-tipo-receita').checked = true;
    } else {
      document.getElementById('radio-tipo-despesa').checked = true;
    }

    document.getElementById('input-data').value = data;
    
    // Valor base original = valor_final - juros + desconto
    const valBase = (valor - juros + desconto > 0) ? (valor - juros + desconto) : valor;
    document.getElementById('input-valor').value = valBase > 0 ? formatarValorMoeda(valBase) : '';
    document.getElementById('input-juros').value = juros > 0 ? formatarValorMoeda(juros) : '';
    document.getElementById('input-desconto').value = desconto > 0 ? formatarValorMoeda(desconto) : '';
    document.getElementById('input-motivo-ajuste').value = motivo;
    document.getElementById('input-descricao').value = descricao;

    const selCat = document.getElementById('input-categoria');
    if (!Array.from(selCat.options).some(opt => opt.value === categoria)) {
      const optExtra = document.createElement('option');
      optExtra.value = categoria;
      optExtra.textContent = categoria;
      selCat.appendChild(optExtra);
    }
    selCat.value = categoria;
    atualizarSubcategorias(subcategoria);

    const selConta = document.getElementById('input-conta');
    if (Array.from(selConta.options).some(opt => opt.value === conta)) {
      selConta.value = conta;
    }
    document.getElementById('input-pago').checked = pago;

    let titularEdicao = (btn.getAttribute('data-titular') || '').trim();
    if (titularEdicao.toLowerCase() === 'aparecida') titularEdicao = 'Família';
    if (!titularEdicao || titularEdicao.toLowerCase() === 'a confirmar') titularEdicao = 'Carlos';
    definirResponsavelLancamento(titularEdicao);

    // Identificação de Recorrência vs Lançamento Avulso
    const RECORRENCIAS_PADRAO = ['copasa', 'cemig', 'youcine', 'wellhub', 'audible', 'claro', 'pós-graduação', 'pos-graduacao', 'internet'];
    const descLower = descricao.toLowerCase();
    const ehRecorrente = Boolean(
      (grp && (grp.startsWith('fixa_') || grp.includes('recorrente'))) ||
      statusRateio === 'fixa_recorrente' ||
      RECORRENCIAS_PADRAO.some(term => descLower.includes(term))
    );

    const blocoRecorr = document.getElementById('bloco-identificacao-recorrencia');
    const badgeAvulso = document.getElementById('badge-lancamento-avulso');
    const badgeInfoRecorr = document.getElementById('badge-info-recorrencia');

    if (ehRecorrente) {
      if (blocoRecorr) blocoRecorr.classList.remove('hidden');
      if (badgeAvulso) badgeAvulso.classList.add('hidden');
      if (badgeInfoRecorr) {
        badgeInfoRecorr.textContent = grp ? grp.replace('fixa_', '').replace(/_/g, ' ') : 'Recorrente Mensal';
      }
      const rEscopo = document.getElementById('escopo-somente-esta');
      if (rEscopo) rEscopo.checked = true;
    } else {
      if (blocoRecorr) blocoRecorr.classList.add('hidden');
      if (badgeAvulso) badgeAvulso.classList.remove('hidden');
      const rEscopo = document.getElementById('escopo-somente-esta');
      if (rEscopo) rEscopo.checked = true;
    }

    // Seção compacta de Juros/Descontos: aberta se houver valores
    const detalhesJuros = document.getElementById('detalhes-juros-descontos');
    if (detalhesJuros) {
      detalhesJuros.open = (juros > 0 || desconto > 0);
    }

    calcularValorFinalLancamento();
    document.getElementById('modal-lancamento').classList.remove('hidden');
    document.getElementById('input-descricao').focus();
  }

  function fecharModalLancamento() {
    document.getElementById('modal-lancamento').classList.add('hidden');
  }

  function atualizarEstiloTipo() {
    // Dinâmico caso necessário
  }

  function formatarValorMoeda(num) {
    return Number(num || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
  }

  function aplicarMascaraMoeda(input) {
    if (!input) return 0.0;
    const digitos = String(input.value || '').replace(/\D/g, '');
    if (!digitos) {
      input.value = '';
      return 0.0;
    }
    const val = parseInt(digitos, 10) / 100;
    input.value = formatarValorMoeda(val);
    return val;
  }

  function parseValorMonetario(val) {
    if (val === null || val === undefined || val === '') return 0.0;
    if (typeof val === 'number') return isNaN(val) ? 0.0 : val;
    const str = String(val).trim();
    const digitos = str.replace(/\D/g, '');
    if (!digitos) return 0.0;
    if (!str.includes('R$') && str.includes('.') && !str.includes(',')) {
      const flt = parseFloat(str);
      if (!isNaN(flt)) return flt;
    }
    return parseInt(digitos, 10) / 100;
  }


  function toggleSplitLancamentoPage() {
    const chk = document.getElementById('lanc-check-split');
    const campos = document.getElementById('lanc-campos-split');
    const wrapUnica = document.getElementById('lanc-wrap-conta-unica');
    if (!chk || !campos) return;
    if (chk.checked) {
      campos.classList.remove('hidden');
      if (wrapUnica) wrapUnica.classList.add('hidden');
      calcularSplitLancamentoPageRestante();
    } else {
      campos.classList.add('hidden');
      if (wrapUnica) wrapUnica.classList.remove('hidden');
    }
  }

  function calcularSplitLancamentoPageRestante() {
    const valOriginal = parseValorMonetario(document.getElementById('input-valor')?.value);
    const juros = parseValorMonetario(document.getElementById('input-juros')?.value);
    const desconto = parseValorMonetario(document.getElementById('input-desconto')?.value);
    const total = Math.max(0, valOriginal + juros - desconto);

    const v1El = document.getElementById('lanc-input-split-valor-1');
    const v2El = document.getElementById('lanc-input-split-valor-2');
    const aviso = document.getElementById('lanc-split-aviso');

    let v1 = 0;
    if (v1El && v1El.value) {
      v1 = parseValorMonetario(v1El.value);
    } else if (v1El && total > 0) {
      v1 = Math.round((total * 0.6) * 100) / 100;
      v1El.value = formatarValorMoeda(v1);
    }

    const v2 = Math.max(0, Math.round((total - v1) * 100) / 100);
    if (v2El) {
      v2El.value = formatarValorMoeda(v2);
    }

    if (aviso) {
      const soma = Math.round((v1 + v2) * 100) / 100;
      const ok = Math.abs(soma - total) < 0.01 && total > 0;
      aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
      aviso.textContent = `Total dividido: R$ ${v1.toFixed(2).replace('.', ',')} + R$ ${v2.toFixed(2).replace('.', ',')} = R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
    }
  }

  function validarSplitLancamentoPageManual() {
    const valOriginal = parseValorMonetario(document.getElementById('input-valor')?.value);
    const juros = parseValorMonetario(document.getElementById('input-juros')?.value);
    const desconto = parseValorMonetario(document.getElementById('input-desconto')?.value);
    const total = Math.max(0, valOriginal + juros - desconto);

    const v1 = parseValorMonetario(document.getElementById('lanc-input-split-valor-1')?.value);
    const v2 = parseValorMonetario(document.getElementById('lanc-input-split-valor-2')?.value);
    const soma = Math.round((v1 + v2) * 100) / 100;
    const aviso = document.getElementById('lanc-split-aviso');

    if (aviso) {
      const ok = Math.abs(soma - total) < 0.01 && total > 0;
      aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
      aviso.textContent = `Total dividido: R$ ${v1.toFixed(2).replace('.', ',')} + R$ ${v2.toFixed(2).replace('.', ',')} = R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
    }
  }

  async function salvarLancamento(event) {
    event.preventDefault();
    const btn = document.getElementById('btn-submit-lancamento');
    const idEdicao = document.getElementById('input-id').value;
    btn.disabled = true;
    btn.textContent = 'Salvando...';

    const form = document.getElementById('form-novo-lancamento');
    const formData = new FormData(form);

    // Garante que o valor enviado seja o Valor Final (Original + Juros - Desconto)
    const valOriginal = parseValorMonetario(document.getElementById('input-valor').value);
    const juros = parseValorMonetario(document.getElementById('input-juros').value);
    const desconto = parseValorMonetario(document.getElementById('input-desconto').value);
    const motivoAjuste = document.getElementById('input-motivo-ajuste').value.trim();
    const valFinal = Math.max(0, valOriginal + juros - desconto);

    formData.set('valor', valFinal.toFixed(2));
    formData.set('juros', juros.toFixed(2));
    formData.set('desconto', desconto.toFixed(2));
    formData.set('motivo_ajuste', motivoAjuste);

    const chkPageSplit = document.getElementById('lanc-check-split');
    const tipoVal = document.getElementById('input-tipo')?.value || 'despesa';
    if (!idEdicao && tipoVal === 'despesa' && chkPageSplit && chkPageSplit.checked) {
      const c1 = document.getElementById('lanc-select-split-conta-1')?.value || 'Mercado Pago';
      const c2 = document.getElementById('lanc-select-split-conta-2')?.value || 'Dinheiro / Carteira';
      const v1 = parseValorMonetario(document.getElementById('lanc-input-split-valor-1')?.value);
      const v2 = parseValorMonetario(document.getElementById('lanc-input-split-valor-2')?.value);

      if (v1 <= 0 || v2 <= 0) {
        showToast('Atenção', 'Informe valores válidos para ambas as contas no split.', true);
        btn.disabled = false;
        btn.textContent = 'Salvar Lançamento';
        return;
      }
      if (Math.abs((v1 + v2) - valFinal) > 0.01) {
        showToast('Atenção', `A soma das contas (R$ ${(v1+v2).toFixed(2)}) deve ser igual ao total (R$ ${valFinal.toFixed(2)}).`, true);
        btn.disabled = false;
        btn.textContent = 'Salvar Lançamento';
        return;
      }

      formData.set('split_pagamento', '1');
      formData.set('conta', c1);
      formData.set('conta_2', c2);
      formData.set('valor_1', v1.toFixed(2));
      formData.set('valor_2', v2.toFixed(2));
    } else {
      formData.set('split_pagamento', '0');
    }

    // Escopo de edição (somente_esta, esta_e_proximas, toda_serie)
    const rEscopoChecked = document.querySelector('input[name="escopo_edicao"]:checked');
    if (rEscopoChecked) {
      formData.set('escopo_edicao', rEscopoChecked.value);
    } else {
      formData.set('escopo_edicao', 'somente_esta');
    }

    const url = idEdicao ? '/api/lancamentos/editar' : '/api/lancamentos';

    try {
      const res = await fetch(url, {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      if (data.status === 'sucesso' || data.sucesso) {
        showToast(idEdicao ? 'Lançamento Atualizado!' : 'Lançamento Registrado!', data.mensagem || 'Operação realizada com sucesso!');
        setTimeout(() => location.reload(), 800);
      } else {
        showToast('Erro ao Salvar', data.erro || data.detail || 'Falha ao salvar lançamento', true);
        btn.disabled = false;
        btn.textContent = idEdicao ? 'Salvar Alterações' : 'Salvar Lançamento';
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      btn.disabled = false;
      btn.textContent = idEdicao ? 'Salvar Alterações' : 'Salvar Lançamento';
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    atualizarSubcategorias();
    
    // Inicialização da ordenação e preferência salva
    const urlParams = new URLSearchParams(window.location.search);
    const ordemUrl = urlParams.get('ordem');
    let ordemPreferida = 'crescente';
    try {
      ordemPreferida = localStorage.getItem('oikos_ordem_lancamentos') || 'crescente';
    } catch(e) {}

    if (!ordemUrl && ordemPreferida && ordemPreferida !== ordemAtual) {
      alterarOrdenacao(ordemPreferida);
    } else {
      if (ordemUrl) {
        ordemAtual = (ordemUrl === 'decrescente') ? 'decrescente' : 'crescente';
        try { localStorage.setItem('oikos_ordem_lancamentos', ordemAtual); } catch(e) {}
      }
      atualizarBotoesOrdemUI(ordemAtual);
    }

    if (urlParams.get('filtro') === 'atrasadas') {
      setFiltroStatus('atrasadas');
    } else {
      atualizarBotoesFiltro();
      filtrarTabela();
    }

    const modalId = urlParams.get('modal_id') || urlParams.get('editar_id');
    if (modalId) {
      setTimeout(() => abrirGavetaEditarLancamentoDireto(modalId), 150);
    } else if (urlParams.get('novo_lancamento') === '1') {
      setTimeout(() => abrirModalLancamento(), 150);
    }
  });
