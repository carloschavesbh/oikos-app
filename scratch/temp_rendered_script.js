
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

    // =========================================================================
  // ESTADO GLOBAL DE FILTROS & MODOS DE VISUALIZAÇÃO (ORGANIZZE)
  // =========================================================================
  let filtroOrigemAtual = 'todas';
  let filtroTipoStatusAtual = 'todos';
  let filtroCategoriaAtual = 'todas';
  let filtroResponsavelAtual = 'todos';
  let modoVisualizacaoAtual = 'fluxo'; // 'fluxo' (esconde avulsas de cartão e mostra fatura) ou 'todos' (mostra avulsas e esconde fatura)

  // Alternância de Dropdowns Flutuantes
  function toggleDropdownTopo(dropdownId) {
    const el = document.getElementById(dropdownId);
    if (!el) return;
    const estaAberto = !el.classList.contains('hidden');
    // Fecha outros dropdowns abertos
    document.querySelectorAll('[id^="dropdown-"], [id^="chip-dropdown-"]').forEach(d => {
      d.classList.add('hidden');
    });
    if (!estaAberto) {
      el.classList.remove('hidden');
    }
  }

  function fecharDropdownTopo(dropdownId) {
    const el = document.getElementById(dropdownId);
    if (el) el.classList.add('hidden');
  }

  // Fecha dropdowns ao clicar fora
  document.addEventListener('click', (e) => {
    if (!e.target.closest('[id^="dropdown-"], [id^="chip-dropdown-"], button[onclick*="toggleDropdownTopo"]')) {
      document.querySelectorAll('[id^="dropdown-"], [id^="chip-dropdown-"]').forEach(d => {
        d.classList.add('hidden');
      });
    }
  });

  // Alternância de Modos de Visualização (Fluxo de Caixa vs Todos os Lançamentos)
  function setModoVisualizacao(modo) {
    modoVisualizacaoAtual = modo;
    const btnIcone = document.getElementById('icone-modo-visao');
    const btnLabel = document.getElementById('label-modo-visao');
    if (modo === 'fluxo') {
      if (btnIcone) btnIcone.textContent = '📑';
      if (btnLabel) btnLabel.textContent = 'Fluxo de Caixa';
    } else {
      if (btnIcone) btnIcone.textContent = '💳';
      if (btnLabel) btnLabel.textContent = 'Todos Lançamentos';
    }
    filtrarTabela();
  }

  // Barra de Busca Expansível
  function alternarBarraBusca() {
    const c = document.getElementById('container-input-busca-topo');
    if (!c) return;
    c.classList.toggle('hidden');
    if (!c.classList.contains('hidden')) {
      const inp = document.getElementById('filtro-busca');
      if (inp) inp.focus();
    }
  }

  function fecharBarraBusca() {
    const c = document.getElementById('container-input-busca-topo');
    if (c) c.classList.add('hidden');
    const inp = document.getElementById('filtro-busca');
    if (inp && inp.value) {
      inp.value = '';
      filtrarTabela();
    }
  }

  // Filtros em Pílulas (Chips)
  function aplicarFiltroOrigem(origem, label) {
    filtroOrigemAtual = origem;
    const lbl = document.getElementById('label-chip-origem');
    const btn = document.getElementById('btn-chip-origem');
    if (lbl) lbl.textContent = origem === 'todas' ? 'Origem' : label;
    if (btn) {
      if (origem !== 'todas') {
        btn.classList.add('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      } else {
        btn.classList.remove('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      }
    }
    fecharDropdownTopo('chip-dropdown-origem');
    atualizarBotaoLimparFiltros();
    filtrarTabela();
  }

  function aplicarFiltroTipoStatus(tipo, label) {
    filtroTipoStatusAtual = tipo;
    const lbl = document.getElementById('label-chip-tipo');
    const btn = document.getElementById('btn-chip-tipo');
    if (lbl) lbl.textContent = tipo === 'todos' ? 'Tipo' : label;
    if (btn) {
      if (tipo !== 'todos') {
        btn.classList.add('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      } else {
        btn.classList.remove('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      }
    }
    fecharDropdownTopo('chip-dropdown-tipo');
    atualizarBotaoLimparFiltros();
    filtrarTabela();
  }

  function aplicarFiltroCategoria(categoria, label) {
    filtroCategoriaAtual = categoria;
    const lbl = document.getElementById('label-chip-categoria');
    const btn = document.getElementById('btn-chip-categoria');
    if (lbl) lbl.textContent = categoria === 'todas' ? 'Categorias' : label;
    if (btn) {
      if (categoria !== 'todas') {
        btn.classList.add('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      } else {
        btn.classList.remove('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      }
    }
    fecharDropdownTopo('chip-dropdown-categoria');
    atualizarBotaoLimparFiltros();
    filtrarTabela();
  }

  function aplicarFiltroResponsavel(resp, label) {
    filtroResponsavelAtual = resp;
    const lbl = document.getElementById('label-chip-responsavel');
    const btn = document.getElementById('btn-chip-responsavel');
    if (lbl) lbl.textContent = resp === 'todos' ? 'Responsável' : label;
    if (btn) {
      if (resp !== 'todos') {
        btn.classList.add('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      } else {
        btn.classList.remove('bg-emerald-500/15', 'text-emerald-600', 'dark:text-emerald-400', 'border-emerald-500/30');
      }
    }
    fecharDropdownTopo('chip-dropdown-responsavel');
    atualizarBotaoLimparFiltros();
    filtrarTabela();
  }

  function atualizarBotaoLimparFiltros() {
    const btn = document.getElementById('btn-limpar-filtros');
    if (!btn) return;
    const temFiltroAtivo = (filtroOrigemAtual !== 'todas' || filtroTipoStatusAtual !== 'todos' || filtroCategoriaAtual !== 'todas' || filtroResponsavelAtual !== 'todos');
    btn.classList.toggle('hidden', !temFiltroAtivo);
  }

  function limparTodosFiltros() {
    filtroOrigemAtual = 'todas';
    filtroTipoStatusAtual = 'todos';
    filtroCategoriaAtual = 'todas';
    filtroResponsavelAtual = 'todos';
    
    aplicarFiltroOrigem('todas', 'Origem');
    aplicarFiltroTipoStatus('todos', 'Tipo');
    aplicarFiltroCategoria('todas', 'Categorias');
    aplicarFiltroResponsavel('todos', 'Responsável');
    
    const inpBusca = document.getElementById('filtro-busca');
    if (inpBusca) inpBusca.value = '';
    
    filtrarTabela();
  }

  // Filtragem da Lista de Transações
  function filtrarTabela() {
    const inpBusca = document.getElementById('filtro-busca');
    const termo = inpBusca ? inpBusca.value.toLowerCase().trim() : '';
    const linhas = document.querySelectorAll('.linha-transacao');
    let visiveis = 0;

    linhas.forEach(linha => {
      const texto = (linha.getAttribute('data-texto') || '').toLowerCase();
      const tipo = linha.getAttribute('data-tipo') || '';
      const statusPago = linha.getAttribute('data-pago') || '0';
      const pago = (statusPago === '1');
      const ehAtrasada = linha.getAttribute('data-atrasada') === '1';
      const ehMesPassado = linha.getAttribute('data-mes-passado') === '1';
      const conta = (linha.getAttribute('data-conta') || '').toLowerCase();
      const categoria = (linha.getAttribute('data-categoria') || '').toLowerCase();
      const responsavel = texto; // inclui titular
      const isFatura = linha.getAttribute('data-is-fatura') === '1' || (linha.getAttribute('data-is-grupo') === '1' && linha.getAttribute('data-tipo-grupo') === 'cartao');
      const isCartaoAvulso = (linha.getAttribute('data-is-cartao') === '1' || conta.includes('cart')) && linha.getAttribute('data-is-grupo') !== '1';

      // 1. Filtro de Busca por Texto
      let atendeBusca = termo === '' || texto.includes(termo);

      // 2. Filtro de Modo de Visão (Fluxo de Caixa vs Todos os Lançamentos)
      let atendeModo = true;
      if (modoVisualizacaoAtual === 'fluxo') {
        // No Fluxo de Caixa: esconde compras avulsas de cartão e mostra a fatura consolidada
        if (isCartaoAvulso && filtroOrigemAtual === 'todas') {
          atendeModo = false;
        }
      } else if (modoVisualizacaoAtual === 'todos') {
        // Em Todos os Lançamentos: oculta a linha da fatura consolidada e exibe cada compra avulsa
        if (isFatura) {
          atendeModo = false;
        }
      }

      // 3. Filtro de Origem
      let atendeOrigem = true;
      if (filtroOrigemAtual !== 'todas') {
        atendeOrigem = conta.includes(filtroOrigemAtual.toLowerCase());
      }

      // 4. Filtro de Tipo e Status
      let atendeTipoStatus = true;
      if (filtroTipoStatusAtual === 'receita') {
        atendeTipoStatus = (tipo === 'receita');
      } else if (filtroTipoStatusAtual === 'despesa') {
        atendeTipoStatus = (tipo === 'despesa');
      } else if (filtroTipoStatusAtual === 'pago') {
        atendeTipoStatus = pago;
      } else if (filtroTipoStatusAtual === 'pendente') {
        atendeTipoStatus = !pago;
      } else if (filtroTipoStatusAtual === 'atrasadas') {
        atendeTipoStatus = ehAtrasada;
      }

      // 5. Filtro de Categoria
      let atendeCategoria = true;
      if (filtroCategoriaAtual !== 'todas') {
        atendeCategoria = texto.includes(filtroCategoriaAtual.toLowerCase());
      }

      // 6. Filtro de Responsável
      let atendeResp = true;
      if (filtroResponsavelAtual !== 'todos') {
        atendeResp = texto.includes(filtroResponsavelAtual.toLowerCase());
      }

      const deveExibir = atendeBusca && atendeModo && atendeOrigem && atendeTipoStatus && atendeCategoria && atendeResp;

      if (deveExibir) {
        linha.style.display = '';
        visiveis++;
      } else {
        linha.style.display = 'none';
      }
    });

    const msgVazio = document.getElementById('msg-sem-lancamentos');
    if (msgVazio) {
      msgVazio.classList.toggle('hidden', visiveis > 0);
    }
  }

  // =========================================================================
  // TOGGLE RÁPIDO DE STATUS COM JOINHA 👍 (PAGO) vs 👎 (PENDENTE)
  // =========================================================================
  async function aoClicarToggleStatus(event, transacaoId) {
    if (event) event.stopPropagation();

    const btn = document.getElementById(`btn-status-toggle-${transacaoId}`);
    const icone = document.getElementById(`icone-status-${transacaoId}`);
    const txtBadge = document.getElementById(`status-badge-${transacaoId}`);
    const tr = document.getElementById(`linha-tr-${transacaoId}`);

    if (btn) btn.classList.add('opacity-50', 'pointer-events-none');

    try {
      const resp = await fetch(`/api/lancamentos/${transacaoId}/toggle-status`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await resp.json();

      if (data.sucesso) {
        const ehPago = (data.novo_status === 'pago' || data.pago === 1);

        if (icone) icone.textContent = ehPago ? '👍' : '👎';
        if (txtBadge) {
          txtBadge.textContent = ehPago ? 'Pago' : 'Pendente';
          txtBadge.className = ehPago
            ? 'badge-status-pago inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20'
            : 'badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20';
        }

        if (btn) {
          btn.title = ehPago ? 'Pago / Confirmado (Clique para alternar para Pendente)' : 'Pendente (Clique para confirmar baixa)';
          btn.className = ehPago
            ? 'touch-target w-8 h-8 rounded-full flex items-center justify-center transition active:scale-90 cursor-pointer shadow-xs border bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border-emerald-500/30 hover:bg-emerald-500/25'
            : 'touch-target w-8 h-8 rounded-full flex items-center justify-center transition active:scale-90 cursor-pointer shadow-xs border bg-slate-100 dark:bg-slate-800 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 border-slate-200 dark:border-slate-700';
        }

        if (tr) {
          tr.setAttribute('data-pago', ehPago ? '1' : '0');
        }

        // Se a gaveta estiver aberta na mesma transação, atualiza os dados na gaveta também
        if (lancamentoAtivoDrawer && String(lancamentoAtivoDrawer.id) === String(transacaoId)) {
          lancamentoAtivoDrawer.pago = ehPago;
          atualizarCardsVisualizacaoDrawer(lancamentoAtivoDrawer);
        }

        if (typeof showToast === 'function') {
          showToast(ehPago ? 'Confirmado como Pago!' : 'Alterado para Pendente!', data.mensagem || '', false);
        }
      } else {
        alert('Erro ao alterar status: ' + (data.erro || data.detail || 'Falha na requisição.'));
      }
    } catch(err) {
      alert('Erro de conexão ao alterar status: ' + err.message);
    } finally {
      if (btn) btn.classList.remove('opacity-50', 'pointer-events-none');
    }
  }

  // Toggle direto no Drawer
  function aoClicarToggleStatusDrawer() {
    if (!lancamentoAtivoDrawer || !lancamentoAtivoDrawer.id) return;
    aoClicarToggleStatus(null, lancamentoAtivoDrawer.id);
  }

  // =========================================================================
  // GAVETA LATERAL (DRAWER) DE DETALHES & EDIÇÃO (ORGANIZZE)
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
  let modoEdicaoAtivo = false;

  function abrirGavetaEditarLancamentoDireto(id) {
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
        descricao: (tr.querySelector('.group-hover\\:text-emerald-600, .group-hover\\:text-white, p') ? tr.querySelector('.group-hover\\:text-emerald-600, .group-hover\\:text-white, p').textContent.trim() : 'Lançamento'),
        categoria: tr.getAttribute('data-categoria') || 'Alimentação',
        conta: tr.getAttribute('data-conta') || 'Mercado Pago',
        pago: tr.getAttribute('data-pago') === '1',
        ref_externa: tr.getAttribute('data-ref-externa') || ''
      };
    } else {
      dataObj = { id: id };
    }

    lancamentoAtivoDrawer = dataObj;
    atualizarCardsVisualizacaoDrawer(dataObj);
    popularFormularioEdicaoDrawer(dataObj);

    // Inicializa no modo visualização compacta
    alternarModoEdicaoDrawer(false);

    const drawer = document.getElementById('drawer-editar-lancamento');
    const panel = document.getElementById('drawer-lanc-panel');
    if (drawer && panel) {
      drawer.classList.remove('pointer-events-none', 'opacity-0');
      drawer.classList.add('pointer-events-auto', 'opacity-100');
      panel.classList.remove('translate-x-full');
      panel.classList.add('translate-x-0');
      drawer.setAttribute('aria-hidden', 'false');
    }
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

  // Atualiza os Cards Ergonômicos do Modo Visualização
  function atualizarCardsVisualizacaoDrawer(dataObj) {
    const elDesc = document.getElementById('drawer-view-descricao');
    const elTipo = document.getElementById('drawer-view-badge-tipo');
    const elValor = document.getElementById('drawer-view-valor');
    const elAjustes = document.getElementById('drawer-view-ajustes');
    const elCat = document.getElementById('drawer-view-categoria');
    const elSub = document.getElementById('drawer-view-subcategoria');
    const elConta = document.getElementById('drawer-view-conta');
    const elFat = document.getElementById('drawer-view-fatura-info');
    const elData = document.getElementById('drawer-view-data');
    const elLblData = document.getElementById('drawer-view-label-data');
    const elResp = document.getElementById('drawer-view-responsavel');
    const elStatusBadge = document.getElementById('drawer-view-status-badge');
    const elBtnTxt = document.getElementById('txt-btn-drawer-status');
    const elBtnIcone = document.getElementById('icone-btn-drawer-status');
    const elRecCont = document.getElementById('drawer-view-recorrencia-container');
    const elRecTxt = document.getElementById('drawer-view-recorrencia-txt');
    const elObsCont = document.getElementById('drawer-view-obs-container');
    const elObsTxt = document.getElementById('drawer-view-obs-texto');

    if (elDesc) elDesc.textContent = dataObj.descricao || 'Lançamento';
    if (elTipo) {
      elTipo.textContent = dataObj.tipo === 'receita' ? 'Receita' : 'Despesa';
      elTipo.className = dataObj.tipo === 'receita'
        ? 'text-[10px] font-black uppercase px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/25 shrink-0'
        : 'text-[10px] font-black uppercase px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/25 shrink-0';
    }

    if (elValor) {
      elValor.textContent = formatarValorMoeda(dataObj.valor || 0);
      elValor.className = dataObj.tipo === 'receita'
        ? 'text-2xl sm:text-3xl font-black text-emerald-600 dark:text-emerald-400'
        : 'text-2xl sm:text-3xl font-black text-slate-900 dark:text-white';
    }

    if (elAjustes) {
      if ((dataObj.juros || 0) > 0) {
        elAjustes.textContent = `+ ${formatarValorMoeda(dataObj.juros)} de Juros / Encargos`;
        elAjustes.classList.remove('hidden');
      } else if ((dataObj.desconto || 0) > 0) {
        elAjustes.textContent = `- ${formatarValorMoeda(dataObj.desconto)} de Desconto`;
        elAjustes.classList.remove('hidden');
      } else {
        elAjustes.classList.add('hidden');
      }
    }

    if (elCat) elCat.textContent = dataObj.categoria || 'Geral';
    if (elSub) elSub.textContent = dataObj.subcategoria ? `› ${dataObj.subcategoria}` : 'Principal';

    const ehCartao = (dataObj.conta || '').toLowerCase().includes('cart') || (dataObj.conta || '').toLowerCase().includes('inter');
    if (elConta) elConta.textContent = dataObj.conta || 'Mercado Pago';
    if (elFat) elFat.textContent = ehCartao ? 'Fatura Aberta do Cartão' : 'Conta Bancária Direta';

    let dtExib = dataObj.data || '';
    if (dataObj.ref_externa && dataObj.ref_externa.includes('data_compra:')) {
      try {
        dtExib = dataObj.ref_externa.split('data_compra:')[1].trim().split(' ')[0].substring(0, 10);
      } catch(e) {}
    }
    if (elData) elData.textContent = dtExib;
    if (elLblData) elLblData.textContent = ehCartao ? 'Data da Compra' : 'Data de Vencimento';

    if (elResp) elResp.textContent = dataObj.titular || 'Carlos';

    if (elStatusBadge) {
      elStatusBadge.textContent = dataObj.pago ? '✓ Pago / Liquidado' : '⏳ Pendente';
      elStatusBadge.className = dataObj.pago ? 'text-xs font-bold text-emerald-600 dark:text-emerald-400' : 'text-xs font-bold text-amber-500';
    }
    if (elBtnTxt) elBtnTxt.textContent = dataObj.pago ? 'Marcar como Pendente' : 'Confirmar como Pago';
    if (elBtnIcone) elBtnIcone.textContent = dataObj.pago ? '↩️' : '👍';

    // Recorrência
    const grp = dataObj.grupo_parcelamento || '';
    if (elRecCont && elRecTxt) {
      if (grp && (grp.includes('fixa') || grp.includes('recorren') || grp.includes('mensal') || grp.includes('parc'))) {
        elRecTxt.textContent = grp.includes('parc') ? 'Parcelado no Cartão' : 'Despesa fixa • mensal';
        elRecCont.classList.remove('hidden');
      } else {
        elRecCont.classList.add('hidden');
      }
    }

    // Observações
    if (elObsCont && elObsTxt) {
      if (dataObj.motivo) {
        elObsTxt.textContent = dataObj.motivo;
        elObsCont.classList.remove('hidden');
      } else {
        elObsCont.classList.add('hidden');
      }
    }
  }

  // Alterna entre Visualização e Edição
  function alternarModoEdicaoDrawer(forcarEdicao) {
    if (forcarEdicao !== undefined) {
      modoEdicaoAtivo = forcarEdicao;
    } else {
      modoEdicaoAtivo = !modoEdicaoAtivo;
    }

    const blocoVisao = document.getElementById('drawer-bloco-visualizacao');
    const formEdicao = document.getElementById('form-drawer-editar-lancamento');
    const btnToggle = document.getElementById('btn-toggle-modo-drawer');
    const btnCheck = document.getElementById('btn-check-drawer');

    if (blocoVisao) blocoVisao.classList.toggle('hidden', modoEdicaoAtivo);
    if (formEdicao) formEdicao.classList.toggle('hidden', !modoEdicaoAtivo);

    if (btnToggle) {
      btnToggle.innerHTML = modoEdicaoAtivo ? '✕' : '✏️';
      btnToggle.title = modoEdicaoAtivo ? 'Voltar para Detalhes' : 'Editar Lançamento';
    }

    if (btnCheck) {
      btnCheck.title = modoEdicaoAtivo ? 'Salvar Alterações' : 'Confirmar / Salvar';
    }
  }

  function salvarOuConfirmarDrawer() {
    if (modoEdicaoAtivo) {
      const form = document.getElementById('form-drawer-editar-lancamento');
      if (form) form.requestSubmit();
    } else {
      fecharDrawerEditarLancamento();
    }
  }

  // Preenchimento do Formulário de Edição
  function popularFormularioEdicaoDrawer(dataObj) {
    document.getElementById('drawer-lanc-id').value = dataObj.id;
    document.getElementById('drawer-lanc-descricao').value = dataObj.descricao || '';

    let dt = dataObj.data || '';
    if (dataObj.ref_externa && dataObj.ref_externa.includes('data_compra:')) {
      try {
        dt = dataObj.ref_externa.split('data_compra:')[1].trim().split(' ')[0].substring(0, 10);
      } catch(e) {}
    }
    document.getElementById('drawer-lanc-data').value = dt || new Date().toISOString().substring(0, 10);

    if (dataObj.tipo === 'receita') {
      document.getElementById('drawer-tipo-receita').checked = true;
    } else {
      document.getElementById('drawer-tipo-despesa').checked = true;
    }

    const valBase = (dataObj.valor - (dataObj.juros || 0) + (dataObj.desconto || 0) > 0)
      ? (dataObj.valor - (dataObj.juros || 0) + (dataObj.desconto || 0))
      : dataObj.valor;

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

    document.getElementById('drawer-lanc-pago').value = dataObj.pago ? '1' : '0';

    const grp = dataObj.grupo_parcelamento || '';
    const chkRecorr = document.getElementById('drawer-lanc-recorrente');
    if (chkRecorr) {
      chkRecorr.checked = Boolean(grp && (grp.startsWith('fixa_') || grp.includes('recorren')));
      aoAlternarRecorrenciaDrawer();
    }
  }

  function definirResponsavelDrawerLancamento(resp) {
    const input = document.getElementById('drawer-lanc-responsavel');
    if (input) input.value = resp;
    document.querySelectorAll('.btn-resp-drawer').forEach(b => {
      const r = b.getAttribute('data-resp');
      if (r === resp) {
        b.className = 'btn-resp-drawer p-1.5 rounded-xl text-xs font-bold border text-center transition cursor-pointer bg-emerald-600 text-white border-emerald-600 shadow-sm';
      } else {
        b.className = 'btn-resp-drawer p-1.5 rounded-xl text-xs font-bold border text-center transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-800';
      }
    });
  }

  function aoMudarContaDrawerLancamento(contaValor) {
    const sel = document.getElementById('drawer-lanc-conta');
    const selectedOpt = sel.options[sel.selectedIndex];
    const tipo = selectedOpt ? selectedOpt.getAttribute('data-tipo') : '';
    const isCartao = (tipo === 'cartao') || contaValor.toLowerCase().includes('cart') || contaValor.toLowerCase().includes('inter');
    const lblData = document.getElementById('label-drawer-data');
    if (lblData) {
      lblData.textContent = isCartao ? 'Data da Compra *' : 'Data *';
    }
  }

  function toggleSecaoAccordionDrawer(secao) {
    const sRec = document.getElementById('sec-accordion-recorrencia');
    const sObs = document.getElementById('sec-accordion-observacao');
    const sJur = document.getElementById('sec-accordion-juros');

    if (secao === 'recorrencia' && sRec) sRec.classList.toggle('hidden');
    if (secao === 'observacao' && sObs) sObs.classList.toggle('hidden');
    if (secao === 'juros' && sJur) sJur.classList.toggle('hidden');
  }

  function aoAlternarRecorrenciaDrawer() {
    const chk = document.getElementById('drawer-lanc-recorrente');
    const bloco = document.getElementById('bloco-opcoes-recorrencia-drawer');
    if (bloco && chk) {
      bloco.classList.toggle('hidden', !chk.checked);
    }
  }

  function aoMudarTipoTerminoDrawer() {
    const sel = document.getElementById('drawer-lanc-tipo-termino');
    const bloco = document.getElementById('bloco-qtd-parcelas-drawer');
    if (bloco && sel) {
      bloco.classList.toggle('hidden', sel.value !== 'parcelado');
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
  }

  function calcularTotalFinalDrawerLancamento() {
    // Calculo dinamico de totais se necessario
  }

  async function salvarEdicaoLancamentoDrawer(event) {
    if (event) event.preventDefault();
    const btnCheck = document.getElementById('btn-check-drawer');
    const txtOriginal = btnCheck.innerHTML;
    btnCheck.disabled = true;
    btnCheck.innerHTML = '⏳';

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
    const pago = document.getElementById('drawer-lanc-pago').value;
    const recorrente = document.getElementById('drawer-lanc-recorrente').checked ? 1 : 0;
    const frequencia = document.getElementById('drawer-lanc-frequencia').value;
    const tipo_termino = document.getElementById('drawer-lanc-tipo-termino').value;
    const total_parcelas = parseInt(document.getElementById('drawer-lanc-total-parcelas').value || '1', 10);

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
      escopo_edicao: 'somente_esta'
    };

    try {
      const resp = await fetch(`/api/lancamentos/${id}/editar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const res = await resp.json();
      if (resp.ok && (res.sucesso || res.status === 'sucesso')) {
        fecharDrawerEditarLancamento();
        if (typeof showToast === 'function') {
          showToast('Lançamento Atualizado!', res.mensagem || 'Dados gravados com sucesso.');
        }
        setTimeout(() => window.location.reload(), 300);
      } else {
        alert('Erro ao salvar: ' + (res.erro || res.detail || 'Falha ao salvar lançamento.'));
        btnCheck.disabled = false;
        btnCheck.innerHTML = txtOriginal;
      }
    } catch(err) {
      alert('Erro de comunicação: ' + err.message);
      btnCheck.disabled = false;
      btnCheck.innerHTML = txtOriginal;
    }
  }

  function excluirLancamentoDoDrawer() {
    if (!lancamentoAtivoDrawer || !lancamentoAtivoDrawer.id) return;
    const desc = document.getElementById('drawer-lanc-descricao').value || 'Lançamento';
    fecharDrawerEditarLancamento();
    if (typeof excluirLancamento === 'function') {
      excluirLancamento(lancamentoAtivoDrawer.id, desc);
    }
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      fecharDrawerEditarLancamento();
    }
  });

  // Inicialização no carregamento
  document.addEventListener('DOMContentLoaded', () => {
    filtrarTabela();
    const urlParams = new URLSearchParams(window.location.search);
    const editarId = urlParams.get('modal_id') || urlParams.get('editar_id');
    if (editarId) {
      setTimeout(() => abrirGavetaEditarLancamentoDireto(editarId), 200);
    }
  });

