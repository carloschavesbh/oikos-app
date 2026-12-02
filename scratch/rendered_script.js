
    // Registro do Service Worker para PWA
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
          .then(reg => console.log('PWA Service Worker ativo no escopo:', reg.scope))
          .catch(err => console.error('Falha ao registrar PWA Service Worker:', err));
      });
    }

    // Instalação PWA
    let deferredPrompt;
    const pwaBanner = document.getElementById('pwa-install-banner');
    const btnInstall = document.getElementById('btn-install-pwa');

    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      deferredPrompt = e;
      if (pwaBanner) pwaBanner.classList.remove('hidden');
    });

    if (btnInstall) {
      btnInstall.addEventListener('click', async () => {
        if (!deferredPrompt) return;
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        console.log('Decisão PWA:', outcome);
        deferredPrompt = null;
        if (pwaBanner) pwaBanner.classList.add('hidden');
      });
    }

    // Toast de Notificação com suporte a ação (ex: Desfazer)
    let toastTimeoutId = null;
    function showToast(title, message, isError = false, actionText = null, actionCallback = null) {
      const toast = document.getElementById('toast');
      const tTitle = document.getElementById('toast-title');
      const tMsg = document.getElementById('toast-msg');
      const tIcon = document.getElementById('toast-icon');
      const tActionBtn = document.getElementById('toast-action-btn');

      if (!toast || !tTitle || !tMsg) return;

      if (toastTimeoutId) {
        clearTimeout(toastTimeoutId);
        toastTimeoutId = null;
      }

      tTitle.textContent = title;
      tMsg.textContent = message;

      if (isError) {
        tTitle.className = 'font-bold text-sm text-rose-400 truncate';
        if (tIcon) tIcon.textContent = '⚠️';
        toast.className = toast.className.replace('border-emerald-500/50', 'border-rose-500/50');
      } else {
        tTitle.className = 'font-bold text-sm text-emerald-400 truncate';
        if (tIcon) tIcon.textContent = '✅';
        toast.className = toast.className.replace('border-rose-500/50', 'border-emerald-500/50');
      }

      // Configuração de botão de ação (ex: Desfazer)
      if (actionText && typeof actionCallback === 'function' && tActionBtn) {
        tActionBtn.textContent = actionText;
        tActionBtn.classList.remove('hidden');
        tActionBtn.onclick = () => {
          try {
            actionCallback();
          } finally {
            esconderToast();
          }
        };
      } else if (tActionBtn) {
        tActionBtn.classList.add('hidden');
        tActionBtn.onclick = null;
      }

      toast.classList.remove('-translate-y-20', 'opacity-0', 'pointer-events-none');
      toast.classList.add('translate-y-0', 'opacity-100', 'pointer-events-auto');

      const duracao = actionText ? 8000 : 3500;
      toastTimeoutId = setTimeout(esconderToast, duracao);
    }

    function esconderToast() {
      const toast = document.getElementById('toast');
      if (!toast) return;
      toast.classList.remove('translate-y-0', 'opacity-100', 'pointer-events-auto');
      toast.classList.add('-translate-y-20', 'opacity-0', 'pointer-events-none');
      const tActionBtn = document.getElementById('toast-action-btn');
      if (tActionBtn) tActionBtn.classList.add('hidden');
    }

    // Fechamento global de menus dropdown de ações
    function fecharTodosMenusAcoes() {
      document.querySelectorAll('.menu-dropdown-conteudo').forEach(m => m.classList.add('hidden'));
    }

    function toggleMenuAcoes(event, menuId) {
      if (event) {
        event.stopPropagation();
        event.preventDefault();
      }
      const menu = document.getElementById(menuId);
      if (!menu) return;
      const estaAberto = !menu.classList.contains('hidden');
      fecharTodosMenusAcoes();
      if (!estaAberto) {
        menu.classList.remove('hidden');
      }
    }

    document.addEventListener('click', function(e) {
      if (!e.target.closest('.dropdown-acoes-menu')) {
        fecharTodosMenusAcoes();
      }
    });

    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape') {
        fecharTodosMenusAcoes();
      }
    });

    // --- GESTÃO DA SIDEBAR RECOLHÍVEL (EXPANDIR / RECOLHER) ---
    function updateSidebarUI() {
      const isCollapsed = document.documentElement.classList.contains('sidebar-collapsed');
      const toggleText = document.getElementById('sidebar-toggle-text');
      const toggleIcon = document.getElementById('sidebar-toggle-icon');
      if (toggleText) {
        toggleText.textContent = isCollapsed ? 'Expandir Menu' : 'Recolher Menu';
      }
      if (toggleIcon) {
        if (isCollapsed) {
          toggleIcon.classList.add('rotate-180');
        } else {
          toggleIcon.classList.remove('rotate-180');
        }
      }
    }

    function toggleSidebar() {
      const isCollapsed = document.documentElement.classList.toggle('sidebar-collapsed');
      localStorage.setItem('oikos-sidebar-collapsed', isCollapsed ? 'true' : 'false');
      updateSidebarUI();
    }

    // --- CONTROLE DO MOBILE DRAWER (MENU MÓVEL DESLIZANTE) ---
    function toggleMobileDrawer(abrir) {
      const drawer = document.getElementById('mobile-drawer');
      const backdrop = document.getElementById('mobile-drawer-backdrop');
      const panel = document.getElementById('mobile-drawer-panel');
      if (!drawer || !backdrop || !panel) return;

      if (abrir) {
        drawer.classList.remove('hidden');
        document.body.classList.add('overflow-hidden');
        setTimeout(() => {
          backdrop.classList.remove('opacity-0');
          backdrop.classList.add('opacity-100');
          panel.classList.remove('-translate-x-full');
          panel.classList.add('translate-x-0');
        }, 10);
      } else {
        backdrop.classList.remove('opacity-100');
        backdrop.classList.add('opacity-0');
        panel.classList.remove('translate-x-0');
        panel.classList.add('-translate-x-full');
        document.body.classList.remove('overflow-hidden');
        setTimeout(() => {
          drawer.classList.add('hidden');
        }, 300);
      }
    }

    // Fechar drawer móvel com tecla ESC
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        toggleMobileDrawer(false);
      }
    });

    // --- GESTÃO DE TEMA CLARO / NOTURNO (LIGHT & DARK MODE) ---
    function updateThemeUI(isDark) {
      const icon = document.getElementById('theme-icon');
      const text = document.getElementById('theme-text');
      if (icon) icon.textContent = isDark ? '🌙' : '☀️';
      if (text) text.textContent = isDark ? 'Noturno' : 'Claro';

      // Atualizar também nos controles da Sidebar, Topbar Mobile e Mobile Drawer
      const sIcon = document.getElementById('sidebar-theme-icon');
      const sText = document.getElementById('sidebar-theme-text');
      if (sIcon) sIcon.textContent = isDark ? '🌙' : '☀️';
      if (sText) sText.textContent = isDark ? 'Modo Noturno' : 'Modo Claro';

      const mIcon = document.getElementById('mobile-theme-icon');
      if (mIcon) mIcon.textContent = isDark ? '🌙' : '☀️';

      const dIcon = document.getElementById('drawer-theme-icon');
      const dText = document.getElementById('drawer-theme-text');
      if (dIcon) dIcon.textContent = isDark ? '🌙' : '☀️';
      if (dText) dText.textContent = isDark ? 'Modo Noturno' : 'Modo Claro';
    }

    function initTheme() {
      const saved = localStorage.getItem('oikos-theme') || 'dark';
      const isDark = saved === 'dark';
      if (isDark) {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
      updateThemeUI(isDark);
      updateSidebarUI();
    }

    function toggleTheme() {
      const isDark = document.documentElement.classList.contains('dark');
      const newTheme = isDark ? 'light' : 'dark';
      if (newTheme === 'dark') {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
      localStorage.setItem('oikos-theme', newTheme);
      updateThemeUI(newTheme === 'dark');
    }

    // --- CHAT INTELIGENTE OIKOS (GEMINI API) ---
    function toggleOikosChat() {
      const chatWin = document.getElementById('oikos-chat-window');
      if (!chatWin) return;
      const isHidden = chatWin.classList.contains('hidden');
      if (isHidden) {
        chatWin.classList.remove('hidden');
        setTimeout(() => {
          const input = document.getElementById('oikos-chat-input');
          if (input) input.focus();
        }, 100);
      } else {
        chatWin.classList.add('hidden');
      }
    }

    function enviarMensagemSugerida(msg) {
      const input = document.getElementById('oikos-chat-input');
      if (!input) return;
      input.value = msg;
      const form = document.getElementById('oikos-chat-form');
      if (form) form.dispatchEvent(new Event('submit', { cancelable: true }));
    }

    async function enviarMensagemOikosChat(e) {
      if (e) e.preventDefault();
      const input = document.getElementById('oikos-chat-input');
      const messagesContainer = document.getElementById('oikos-chat-messages');
      const typingIndicator = document.getElementById('oikos-chat-typing');
      const sendBtn = document.getElementById('oikos-chat-send-btn');
      const btnIcon = document.getElementById('oikos-chat-btn-icon');
      
      const texto = (input?.value || '').trim();
      if (!texto) return;

      // 1. Renderiza mensagem do usuário
      const userBubble = document.createElement('div');
      userBubble.className = 'flex justify-end';
      userBubble.innerHTML = `
        <div class="bg-gradient-to-r from-emerald-600 to-teal-600 text-white rounded-2xl rounded-tr-none px-3.5 py-2 max-w-[85%] leading-relaxed shadow-sm">
          ${escapeHtml(texto)}
        </div>
      `;

      // Insere antes do typingIndicator se ele existir no DOM
      if (typingIndicator && typingIndicator.parentNode === messagesContainer) {
        messagesContainer.insertBefore(userBubble, typingIndicator);
      } else {
        messagesContainer.appendChild(userBubble);
      }

      // Limpa input e bloqueia envio durante a requisição
      input.value = '';
      input.disabled = true;
      if (sendBtn) sendBtn.disabled = true;
      if (btnIcon) btnIcon.textContent = '⏳';
      if (typingIndicator) {
        typingIndicator.classList.remove('hidden');
        messagesContainer.appendChild(typingIndicator); // Mantém sempre no final
      }
      messagesContainer.scrollTop = messagesContainer.scrollHeight;

      try {
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ mensagem: texto })
        });
        
        let data;
        try {
          data = await response.json();
        } catch (jsonErr) {
          throw new Error('Resposta inválida do servidor.');
        }

        if (typingIndicator) typingIndicator.classList.add('hidden');

        if (!response.ok || (data && data.sucesso === false)) {
          // Balão de aviso/erro amigável no chat
          const avisoTexto = (data && (data.erro || data.resposta)) || 'Não foi possível processar seu pedido.';
          const avisoBubble = document.createElement('div');
          avisoBubble.className = 'flex gap-2 items-start';
          avisoBubble.innerHTML = `
            <div class="w-6 h-6 rounded-full bg-amber-500/20 text-amber-600 dark:text-amber-400 flex items-center justify-center text-xs shrink-0 font-bold">
              ⚠️
            </div>
            <div class="bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-200 border border-amber-200 dark:border-amber-800/60 rounded-2xl rounded-tl-none px-3.5 py-2.5 max-w-[85%] leading-relaxed shadow-sm">
              ${escapeHtml(avisoTexto)}
            </div>
          `;
          messagesContainer.appendChild(avisoBubble);
          return;
        }

        // Formata resposta do assistente (quebras de linha e negrito)
        const respostaFormatada = formatarRespostaChat(data.resposta || 'Comando processado com sucesso.');

        let acaoBadgeHtml = '';
        if (data.acao) {
          acaoBadgeHtml = `
            <div class="mt-2 pt-2 border-t border-emerald-500/20 text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1.5">
              <span>✓</span> Lançamento registrado no extrato
            </div>
          `;
          showToast('Konos', 'Ação registrada com sucesso!');
        }

        const botBubble = document.createElement('div');
        botBubble.className = 'flex gap-2 items-start';
        botBubble.innerHTML = `
          <div class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-xs shrink-0 font-bold">
            🤖
          </div>
          <div class="bg-slate-100 dark:bg-slate-800/90 text-slate-800 dark:text-slate-200 border border-slate-200 dark:border-slate-700/60 rounded-2xl rounded-tl-none px-3.5 py-2.5 max-w-[85%] leading-relaxed shadow-sm">
            <div>${respostaFormatada}</div>
            ${acaoBadgeHtml}
          </div>
        `;
        messagesContainer.appendChild(botBubble);

      } catch (err) {
        if (typingIndicator) typingIndicator.classList.add('hidden');
        const errBubble = document.createElement('div');
        errBubble.className = 'flex gap-2 items-start';
        errBubble.innerHTML = `
          <div class="w-6 h-6 rounded-full bg-rose-500/20 text-rose-500 flex items-center justify-center text-xs shrink-0 font-bold">
            ⚠️
          </div>
          <div class="bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-900/60 rounded-2xl rounded-tl-none px-3.5 py-2.5 max-w-[85%] leading-relaxed shadow-sm">
            ${escapeHtml(err.message || 'Desculpe, ocorreu uma instabilidade ao conectar com o Konos.')}
          </div>
        `;
        messagesContainer.appendChild(errBubble);
      } finally {
        input.disabled = false;
        if (sendBtn) sendBtn.disabled = false;
        if (btnIcon) btnIcon.textContent = '➤';
        input.focus();
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
      }
    }


    // --- GERENCIAMENTO DE BAIXA E PAGAMENTO COM JUROS E DESCONTO ---
    let configBaixaGlobal = null;

    async function abrirModalBaixaGlobal(cfg) {
      configBaixaGlobal = cfg || {};
      const modal = document.getElementById('modal-baixa-pagamento-global');
      if (!modal) return;

      const titulo = document.getElementById('modal-baixa-titulo');
      const subtitulo = document.getElementById('modal-baixa-subtitulo');
      const valOrigFmt = document.getElementById('modal-baixa-valor-original-fmt');
      const valOrigNum = document.getElementById('modal-baixa-valor-original');
      const inpJuros = document.getElementById('modal-baixa-juros');
      const inpDesc = document.getElementById('modal-baixa-desconto');
      const inpData = document.getElementById('modal-baixa-data-pagamento');
      const selConta = document.getElementById('modal-baixa-select-conta');
      const hidId = document.getElementById('modal-baixa-transacao-id');
      const hidModo = document.getElementById('modal-baixa-modo');
      const hidGrupoIds = document.getElementById('modal-baixa-grupo-ids');

      if (titulo) titulo.textContent = cfg.titulo || 'Registrar Pagamento';
      if (subtitulo) subtitulo.textContent = cfg.desc || '';
      if (hidId) hidId.value = cfg.id || '';
      if (hidModo) hidModo.value = cfg.modo || 'individual';
      if (hidGrupoIds) hidGrupoIds.value = Array.isArray(cfg.ids) ? cfg.ids.join(',') : (cfg.ids || '');

      const valNominal = parseFloat(cfg.valorOriginal || cfg.valor || 0);
      if (valOrigNum) valOrigNum.value = valNominal.toFixed(2);
      if (valOrigFmt) valOrigFmt.textContent = valNominal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });

      if (inpJuros) inpJuros.value = '0,00';
      if (inpDesc) inpDesc.value = '0,00';

      const hojeIso = new Date().toISOString().split('T')[0];
      if (inpData) inpData.value = cfg.dataPagamento || hojeIso;

      if (selConta && selConta.options.length === 0) {
        const dados = await carregarOpcoesTransacaoGlobal();
        if (dados && dados.contas) {
          selConta.innerHTML = dados.contas.map(c => {
            const texto = formatarTextoOpcaoConta(c);
            return `<option value="${c.id}">${texto}</option>`;
          }).join('');
        }
      }

      if (selConta) {
        let contaSet = false;
        if (cfg.contaId) {
          for (let opt of selConta.options) {
            if (opt.value === String(cfg.contaId)) {
              selConta.value = opt.value;
              contaSet = true;
              break;
            }
          }
        }
        if (!contaSet && cfg.contaNome) {
          for (let opt of selConta.options) {
            if (opt.textContent.toLowerCase().includes(cfg.contaNome.toLowerCase())) {
              selConta.value = opt.value;
              contaSet = true;
              break;
            }
          }
        }
        if (!contaSet) {
          for (let opt of selConta.options) {
            if (opt.textContent.toLowerCase().includes('mercado pago')) {
              selConta.value = opt.value;
              break;
            }
          }
        }
      }

      recalcularTotalBaixaGlobal();
      modal.classList.remove('hidden');
    }

    function fecharModalBaixaGlobal() {
      const modal = document.getElementById('modal-baixa-pagamento-global');
      if (modal) modal.classList.add('hidden');
      configBaixaGlobal = null;
    }

    function recalcularTotalBaixaGlobal() {
      const orig = parseFloat(document.getElementById('modal-baixa-valor-original')?.value || '0');
      const jurosRaw = (document.getElementById('modal-baixa-juros')?.value || '0').replace(/\./g, '').replace(',', '.');
      const descRaw = (document.getElementById('modal-baixa-desconto')?.value || '0').replace(/\./g, '').replace(',', '.');
      
      const juros = parseFloat(jurosRaw) || 0;
      const desc = parseFloat(descRaw) || 0;

      const total = Math.max(0, orig + juros - desc);
      const valTotalInput = document.getElementById('modal-baixa-valor-total');
      const valTotalFmt = document.getElementById('modal-baixa-valor-total-fmt');
      if (valTotalInput) valTotalInput.value = total.toFixed(2);
      if (valTotalFmt) valTotalFmt.textContent = total.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
    }

    async function submeterBaixaPagamentoGlobal(e) {
      e.preventDefault();
      const btn = document.getElementById('btn-submit-baixa-global');
      const spinner = document.getElementById('btn-submit-baixa-spinner');
      const btnTxt = document.getElementById('btn-submit-baixa-texto');
      if (btn) btn.disabled = true;
      if (spinner) spinner.classList.remove('hidden');
      if (btnTxt) btnTxt.textContent = 'Processando...';

      const hidId = document.getElementById('modal-baixa-transacao-id')?.value;
      const modo = document.getElementById('modal-baixa-modo')?.value || 'individual';
      const grupoIdsStr = document.getElementById('modal-baixa-grupo-ids')?.value || '';
      const valorOrig = parseFloat(document.getElementById('modal-baixa-valor-original')?.value || '0');
      const juros = parseFloat((document.getElementById('modal-baixa-juros')?.value || '0').replace(/\./g, '').replace(',', '.')) || 0;
      const desconto = parseFloat((document.getElementById('modal-baixa-desconto')?.value || '0').replace(/\./g, '').replace(',', '.')) || 0;
      const valorPago = parseFloat(document.getElementById('modal-baixa-valor-total')?.value || '0');
      const contaId = parseInt(document.getElementById('modal-baixa-select-conta')?.value || '1', 10);
      const dataPagamento = document.getElementById('modal-baixa-data-pagamento')?.value;

      try {
        let url = '';
        let bodyData = {};

        if (modo === 'pagaleve') {
          url = '/api/pagaleve/pagar-selecionadas';
          const ids = grupoIdsStr.split(',').map(x => parseInt(x.trim(), 10)).filter(x => !isNaN(x));
          bodyData = {
            parcela_ids: ids,
            juros: juros,
            desconto: desconto,
            valor_pago: valorPago,
            conta_id: contaId,
            data_pagamento: dataPagamento
          };
        } else if (modo === 'grupo') {
          url = '/api/grupo/baixar';
          const ids = grupoIdsStr.split(',').map(x => parseInt(x.trim(), 10)).filter(x => !isNaN(x));
          bodyData = {
            transacao_ids: ids,
            juros: juros,
            desconto: desconto,
            valor_pago: valorPago,
            conta_id: contaId,
            data_pagamento: dataPagamento
          };
        } else {
          url = `/api/baixa/${hidId}`;
          bodyData = {
            valor_original: valorOrig,
            juros: juros,
            desconto: desconto,
            valor_pago: valorPago,
            conta_id: contaId,
            data_pagamento: dataPagamento
          };
        }

        const res = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(bodyData)
        });
        const dataJson = await res.json();

        if (res.ok && dataJson.sucesso) {
          showToast('Baixa Concluída!', dataJson.mensagem || 'Pagamento registrado com sucesso!');
          fecharModalBaixaGlobal();
          setTimeout(() => window.location.reload(), 600);
        } else {
          showToast('Erro ao Baixar', dataJson.erro || 'Falha na operação.', true);
          if (btn) btn.disabled = false;
          if (spinner) spinner.classList.add('hidden');
          if (btnTxt) btnTxt.textContent = 'Confirmar Pagamento';
        }
      } catch (err) {
        showToast('Erro de Conexão', err.message || 'Falha de comunicação com o servidor.', true);
        if (btn) btn.disabled = false;
        if (spinner) spinner.classList.add('hidden');
        if (btnTxt) btnTxt.textContent = 'Confirmar Pagamento';
      }
    }

    // Alias global
    window.abrirModalBaixa = function(id, desc, val, contaNome, contaId) {
      abrirModalBaixaGlobal({
        id: id,
        desc: desc,
        valorOriginal: parseFloat(val) || 0,
        contaNome: contaNome,
        contaId: contaId,
        modo: 'individual'
      });
    };



    // Aliases para compatibilidade total
    window.enviarMensagemOikosChat = enviarMensagemOikosChat;
    window.executarEnviarMensagemChat = enviarMensagemOikosChat;


    function escapeHtml(str) {
      return str.replace(/[&<>'"]/g, 
        tag => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[tag] || tag)
      );
    }

    function formatarRespostaChat(texto) {
      let safe = escapeHtml(texto);
      safe = safe.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      safe = safe.replace(/\n/g, '<br>');
      return safe;
    }

    // Inicializa listeners e estado do tema
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', initTheme);
    } else {
      initTheme();
    }
  // =========================================================================
    // [ CONTROLES DO BOTÃO GLOBAL "+" E MODAL DE TRANSAÇÕES ]
    // =========================================================================
    let cacheOpcoesGlobal = null;
    let abaAtualGlobal = 'despesa';

    function alternarMenuGlobalTransacoes(e) {
      if (e) e.stopPropagation();
      const menu = document.getElementById('menu-dropdown-global');
      if (menu) {
        menu.classList.toggle('hidden');
      }
    }

    async function carregarOpcoesTransacaoGlobal() {
      if (cacheOpcoesGlobal) return cacheOpcoesGlobal;
      try {
        const res = await fetch('/api/opcoes-transacao-global');
        if (res.ok) {
          cacheOpcoesGlobal = await res.json();
          return cacheOpcoesGlobal;
        }
      } catch (err) {
        console.warn('Erro ao carregar opções globais:', err);
      }
      return null;
    }

    function formatarTextoOpcaoConta(c) {
      if (!c) return '';
      // Limpa qualquer nome de arquivo de ícone (.svg/.png) que tenha vazado
      let nome = (c.nome || '').replace(/[\w\-]+\.(svg|png)/gi, '').trim();

      // Cofrinhos: preserva ou insere emoji 🏛️ antes do nome
      if (c.tipo === 'cofrinho') {
        const iconeStr = (c.icone || '').trim();
        const emoji = (iconeStr && !iconeStr.toLowerCase().endsWith('.svg') && !iconeStr.toLowerCase().endsWith('.png')) ? iconeStr : '🏛️';
        if (!nome.startsWith('🏛️') && !nome.startsWith('🏦')) {
          return `${emoji} ${nome}`.trim();
        }
        return nome;
      }

      // Se tiver emoji ou símbolo textual no campo icone (que NÃO seja arquivo de imagem)
      if (c.icone && !c.icone.toLowerCase().endsWith('.svg') && !c.icone.toLowerCase().endsWith('.png')) {
        return `${c.icone} ${nome}`.trim();
      }

      // Contas bancárias tradicionais (Mercado Pago, 99Pay, Carteira): texto exclusivamente amigável
      return nome;
    }

    function popularSelectsContasGlobal(dadosContas) {
      if (!dadosContas || !Array.isArray(dadosContas)) return;
      const selConta = document.getElementById('global-select-conta');
      const selOrig = document.getElementById('global-select-origem');
      const selDest = document.getElementById('global-select-destino');
      const selSplit1 = document.getElementById('global-select-split-conta-1');
      const selSplit2 = document.getElementById('global-select-split-conta-2');

      const optionsHtml = dadosContas.map(c => {
        const texto = formatarTextoOpcaoConta(c);
        return `<option value="${c.id}">${texto}</option>`;
      }).join('');

      // Opções agrupadas de cartões de crédito reais
      let optionsCartoesHtml = '';
      const cartoesLista = (cacheOpcoesGlobal && cacheOpcoesGlobal.cartoes) || [];
      if (cartoesLista && cartoesLista.length > 0) {
        optionsCartoesHtml = '<optgroup label="💳 Cartões de Crédito">' +
          cartoesLista.map(c => {
            return `<option value="cartao_${c.id}" data-tipo="cartao" data-fech="${c.dia_fechamento || 1}" data-venc="${c.dia_vencimento || 7}" data-titular="${c.titular || 'Carlos'}">💳 ${c.nome} (•••• ${c.ultimos_digitos || '0000'})</option>`;
          }).join('') +
          '</optgroup>';
      }

      if (selConta) {
        const valAnterior = selConta.value;
        selConta.innerHTML = optionsHtml + optionsCartoesHtml;
        if (valAnterior && Array.from(selConta.options).some(o => o.value === String(valAnterior))) {
          selConta.value = valAnterior;
        }
      }
      if (selOrig) {
        const valAnterior = selOrig.value;
        selOrig.innerHTML = optionsHtml;
        if (valAnterior && Array.from(selOrig.options).some(o => o.value === String(valAnterior))) {
          selOrig.value = valAnterior;
        }
      }
      if (selDest) {
        const valAnterior = selDest.value;
        selDest.innerHTML = dadosContas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
        if (valAnterior && Array.from(selDest.options).some(o => o.value === String(valAnterior))) {
          selDest.value = valAnterior;
        }
      }
      if (selSplit1) {
        const valAnt = selSplit1.value;
        selSplit1.innerHTML = optionsHtml;
        if (valAnt && Array.from(selSplit1.options).some(o => o.value === String(valAnt))) {
          selSplit1.value = valAnt;
        }
      }
      if (selSplit2) {
        const valAnt = selSplit2.value;
        selSplit2.innerHTML = dadosContas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
        if (valAnt && Array.from(selSplit2.options).some(o => o.value === String(valAnt))) {
          selSplit2.value = valAnt;
        }
      }
    }

    async function abrirModalTransacaoGlobal(tipo) {
      const menu = document.getElementById('menu-dropdown-global');
      if (menu) menu.classList.add('hidden');

      const modal = document.getElementById('modal-transacao-global');
      if (!modal) return;

      // Popula selects com opções reais
      const dados = await carregarOpcoesTransacaoGlobal();
      if (dados) {
        // Data padrão
        const inputData = document.getElementById('global-input-data');
        if (inputData && !inputData.value) inputData.value = dados.hoje;

        const inputDataCartao = document.getElementById('global-cartao-data');
        if (inputDataCartao && !inputDataCartao.value) inputDataCartao.value = dados.hoje;

        // Montagem das contas preservando emojis de cofrinhos e removendo qualquer resíduo de .svg
        popularSelectsContasGlobal(dados.contas);
        popularSelectsAbaCartao(dados);
      }

      mudarAbaModalGlobal(tipo || 'despesa');
      modal.classList.remove('hidden');
    }

    function fecharModalTransacaoGlobal() {
      const val = document.getElementById('global-input-valor')?.value;
      const desc = document.getElementById('global-input-descricao')?.value;
      const descCartao = document.getElementById('global-cartao-descricao')?.value;
      const valSimpCartao = document.getElementById('global-cartao-valor-simples')?.value;
      const valLiqCartao = document.getElementById('global-cartao-valor-liquido')?.value;

      const temDadosPadrao = ((val && val !== '0,00') || (desc && desc.trim()));
      const temDadosCartao = ((descCartao && descCartao.trim()) || (valSimpCartao && valSimpCartao !== '0,00') || (valLiqCartao && valLiqCartao !== '0,00'));

      if (temDadosPadrao || temDadosCartao) {
        if (!confirm('Deseja fechar sem salvar? Os dados digitados serão perdidos.')) return;
      }
      fecharModalSemConfirmacao();
    }

    function toggleSplitGlobalLancamento() {
      const chk = document.getElementById('global-check-split');
      const campos = document.getElementById('global-campos-split');
      const blocoPadraoConta = document.getElementById('global-wrap-conta-unica');
      if (!chk || !campos) return;
      if (chk.checked) {
        campos.classList.remove('hidden');
        if (blocoPadraoConta) blocoPadraoConta.classList.add('hidden');
        calcularSplitGlobalRestante();
      } else {
        campos.classList.add('hidden');
        if (blocoPadraoConta) blocoPadraoConta.classList.remove('hidden');
      }
    }

    function calcularSplitGlobalRestante() {
      const valStr = document.getElementById('global-input-valor')?.value || '0';
      const total = parseFloat(valStr.replace(/\./g, '').replace(',', '.')) || 0;
      const v1El = document.getElementById('global-input-split-valor-1');
      const v2El = document.getElementById('global-input-split-valor-2');
      const aviso = document.getElementById('global-split-aviso');

      let v1 = 0;
      if (v1El && v1El.value) {
        v1 = parseFloat(v1El.value.replace(/\./g, '').replace(',', '.')) || 0;
      } else if (v1El && total > 0) {
        v1 = Math.round((total * 0.6) * 100) / 100;
        v1El.value = v1.toFixed(2).replace('.', ',');
        aplicarMascaraMoedaGlobal(v1El);
      }

      const v2 = Math.max(0, Math.round((total - v1) * 100) / 100);
      if (v2El) {
        v2El.value = v2.toFixed(2).replace('.', ',');
        aplicarMascaraMoedaGlobal(v2El);
      }

      if (aviso) {
        const soma = Math.round((v1 + v2) * 100) / 100;
        const ok = Math.abs(soma - total) < 0.01 && total > 0;
        aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
        aviso.textContent = `Total dividido: R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
      }
    }

    function validarSplitGlobalManual() {
      const valStr = document.getElementById('global-input-valor')?.value || '0';
      const total = parseFloat(valStr.replace(/\./g, '').replace(',', '.')) || 0;
      const v1Str = document.getElementById('global-input-split-valor-1')?.value || '0';
      const v2Str = document.getElementById('global-input-split-valor-2')?.value || '0';
      const v1 = parseFloat(v1Str.replace(/\./g, '').replace(',', '.')) || 0;
      const v2 = parseFloat(v2Str.replace(/\./g, '').replace(',', '.')) || 0;
      const soma = Math.round((v1 + v2) * 100) / 100;
      const aviso = document.getElementById('global-split-aviso');
      if (aviso) {
        const ok = Math.abs(soma - total) < 0.01 && total > 0;
        aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
        aviso.textContent = `Total dividido: R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
      }
    }

    async function interpretarTransacaoComIA() {
      const input = document.getElementById('ia-input-texto');
      const btn = document.getElementById('btn-interpretar-ia');
      const spinner = document.getElementById('ia-spinner');
      const btnLabel = document.getElementById('ia-btn-label');
      const statusEl = document.getElementById('ia-interpretar-status');

      const texto = (input?.value || '').trim();
      if (!texto) {
        showToast('Atenção', 'Digite ou cole uma frase para a IA interpretar.', true);
        input?.focus();
        return;
      }

      btn.disabled = true;
      if (spinner) spinner.classList.remove('hidden');
      if (btnLabel) btnLabel.textContent = 'Interpretando...';
      if (statusEl) {
        statusEl.textContent = 'Processando com IA...';
        statusEl.className = 'text-[10px] text-emerald-500 font-semibold animate-pulse';
      }

      try {
        const res = await fetch('/api/ia/interpretar-transacao', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ texto: texto })
        });
        const data = await res.json();

        if (data.sucesso && data.dados) {
          const d = data.dados;

          // 1. Alterna para a aba correspondente (despesa ou receita)
          const tipoAlvo = (d.tipo || 'despesa').toLowerCase() === 'receita' ? 'receita' : 'despesa';
          mudarAbaModalGlobal(tipoAlvo);

          // 2. Preenche o Valor formatado
          const inpVal = document.getElementById('global-input-valor');
          if (inpVal && d.valor) {
            inpVal.value = Number(d.valor).toFixed(2).replace('.', ',');
            aplicarMascaraMoedaGlobal(inpVal);
          }

          // 3. Preenche a Data
          const inpData = document.getElementById('global-input-data');
          if (inpData && d.data) {
            inpData.value = d.data;
            if (typeof atualizarPreviaCartaoGlobal === 'function') {
              atualizarPreviaCartaoGlobal();
            }
          }

          // 4. Preenche a Descrição
          const inpDesc = document.getElementById('global-input-descricao');
          if (inpDesc && d.descricao) {
            inpDesc.value = d.descricao;
          }

          // 5. Preenche Categoria
          const selCat = document.getElementById('global-select-categoria');
          if (selCat && d.categoria_sugerida) {
            const catSugerida = d.categoria_sugerida.trim();
            let achou = false;
            for (let opt of selCat.options) {
              if (opt.value.toLowerCase() === catSugerida.toLowerCase() || opt.textContent.toLowerCase().includes(catSugerida.toLowerCase())) {
                selCat.value = opt.value;
                achou = true;
                break;
              }
            }
            if (!achou) {
              const newOpt = document.createElement('option');
              newOpt.value = catSugerida;
              newOpt.textContent = catSugerida;
              selCat.appendChild(newOpt);
              selCat.value = catSugerida;
            }
          }

          // 6. Preenche Conta/Forma
          const selConta = document.getElementById('global-select-conta');
          if (selConta && d.conta_sugerida) {
            const contaSug = d.conta_sugerida.toLowerCase();
            for (let opt of selConta.options) {
              const txt = opt.textContent.toLowerCase();
              if (txt.includes(contaSug) || 
                  (contaSug.includes('mercado') && txt.includes('mercado')) || 
                  (contaSug.includes('dinheiro') && txt.includes('dinheiro')) || 
                  (contaSug.includes('99') && txt.includes('99'))) {
                selConta.value = opt.value;
                verificarContaCartaoGlobal();
                break;
              }
            }
          }

          showToast('IA Interpretou!', 'Confira os dados sugeridos e clique em Salvar.');
          if (statusEl) {
            statusEl.textContent = 'Interpretado com sucesso! ✓';
            statusEl.className = 'text-[10px] text-emerald-600 dark:text-emerald-400 font-bold';
          }
        } else {
          showToast('Aviso da IA', data.erro || 'Não foi possível extrair dados desta frase.', true);
          if (statusEl) {
            statusEl.textContent = 'Não compreendido';
            statusEl.className = 'text-[10px] text-rose-500 font-semibold';
          }
        }
      } catch (err) {
        showToast('Erro de Conexão', err.message || 'Falha ao conectar com o serviço de IA.', true);
        if (statusEl) {
          statusEl.textContent = 'Erro de conexão';
          statusEl.className = 'text-[10px] text-rose-500 font-semibold';
        }
      } finally {
        btn.disabled = false;
        if (spinner) spinner.classList.add('hidden');
        if (btnLabel) btnLabel.textContent = 'Interpretar';
      }
    }


    function mudarAbaModalGlobal(tipo) {
      abaAtualGlobal = tipo;
      document.getElementById('global-input-tipo').value = tipo;

      const blocoSplitContainer = document.getElementById('global-bloco-split-container');
      if (blocoSplitContainer) {
        if (tipo === 'despesa') {
          blocoSplitContainer.classList.remove('hidden');
        } else {
          blocoSplitContainer.classList.add('hidden');
          const chk = document.getElementById('global-check-split');
          if (chk) { chk.checked = false; toggleSplitGlobalLancamento(); }
        }
      }

      // Abas visuais
      const tabs = ['despesa', 'receita', 'cartao', 'transferencia', 'recorrencia', 'pagaleve'];
      tabs.forEach(t => {
        const btn = document.getElementById(`tab-global-${t}`);
        if (btn) {
          if (t === tipo) {
            btn.className = 'flex-1 py-1.5 px-2 rounded-lg text-center transition cursor-pointer bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-sm font-extrabold';
          } else {
            btn.className = 'flex-1 py-1.5 px-2 rounded-lg text-center transition cursor-pointer text-slate-600 dark:text-slate-400 hover:text-slate-900';
          }
        }
      });

      // Título e Ícone
      const titulos = {
        'despesa': ['🔴', 'Nova Despesa'],
        'receita': ['🟢', 'Nova Receita'],
        'cartao': ['💳', 'Nova Compra no Cartão'],
        'transferencia': ['🔄', 'Transferência entre Contas'],
        'recorrencia': ['🔁', 'Nova Despesa Recorrente'],
        'pagaleve': ['⚡', 'Nova Compra Paga Leve']
      };
      const info = titulos[tipo] || titulos['despesa'];
      document.getElementById('global-modal-icone').textContent = info[0];
      document.getElementById('global-modal-titulo').textContent = info[1];

      // Blocos de campos
      const blocoComum = document.getElementById('bloco-campos-comuns-global');
      const blocoPadrao = document.getElementById('bloco-campos-padrao');
      const blocoCartao = document.getElementById('painel-modal-cartao');
      const blocoTransf = document.getElementById('bloco-campos-transferencia');
      const blocoRecorr = document.getElementById('bloco-campos-recorrencia');
      const blocoPL = document.getElementById('bloco-campos-pagaleve');
      const blocoStatus = document.getElementById('bloco-status-pagamento');

      // Inputs comuns com required
      const inpVal = document.getElementById('global-input-valor');
      const inpData = document.getElementById('global-input-data');
      const inpDesc = document.getElementById('global-input-descricao');

      // Ocultar todos por padrão
      if (blocoComum) blocoComum.classList.remove('hidden');
      if (blocoPadrao) blocoPadrao.classList.add('hidden');
      if (blocoCartao) blocoCartao.classList.add('hidden');
      if (blocoTransf) blocoTransf.classList.add('hidden');
      if (blocoRecorr) blocoRecorr.classList.add('hidden');
      if (blocoPL) blocoPL.classList.add('hidden');
      if (blocoStatus) blocoStatus.classList.add('hidden');

      if (inpVal) inpVal.setAttribute('required', 'required');
      if (inpData) inpData.setAttribute('required', 'required');
      if (inpDesc) inpDesc.setAttribute('required', 'required');

      // Garante que o select de contas permaneça limpo e populado ao trocar de aba
      if (cacheOpcoesGlobal && cacheOpcoesGlobal.contas) {
        popularSelectsContasGlobal(cacheOpcoesGlobal.contas);
      }

      const selCat = document.getElementById('global-select-categoria');
      if (cacheOpcoesGlobal && selCat) {
        if (tipo === 'receita') {
          selCat.innerHTML = cacheOpcoesGlobal.categorias_receita.map(c => `<option value="${c}">${c}</option>`).join('');
        } else {
          selCat.innerHTML = cacheOpcoesGlobal.categorias_despesa.map(c => `<option value="${c}">${c}</option>`).join('');
        }
      }

      if (tipo === 'cartao') {
        if (blocoComum) blocoComum.classList.add('hidden');
        if (blocoCartao) blocoCartao.classList.remove('hidden');
        if (inpVal) inpVal.removeAttribute('required');
        if (inpData) inpData.removeAttribute('required');
        if (inpDesc) inpDesc.removeAttribute('required');

        if (cacheOpcoesGlobal) {
          popularSelectsAbaCartao(cacheOpcoesGlobal);
          const inpDataCartao = document.getElementById('global-cartao-data');
          if (inpDataCartao && !inpDataCartao.value) {
            inpDataCartao.value = cacheOpcoesGlobal.hoje || new Date().toISOString().substring(0, 10);
          }
        }
        atualizarPreviaFaturaAbaCartao();
        calcularValoresAbaCartao();
      } else if (tipo === 'transferencia') {
        blocoTransf.classList.remove('hidden');
      } else if (tipo === 'recorrencia') {
        blocoPadrao.classList.remove('hidden');
        blocoRecorr.classList.remove('hidden');
        if (typeof carregarRecorrenciasAtivasGlobal === 'function') {
          carregarRecorrenciasAtivasGlobal(false);
        }
      } else if (tipo === 'pagaleve') {
        blocoPL.classList.remove('hidden');
      } else {
        blocoPadrao.classList.remove('hidden');
        blocoStatus.classList.remove('hidden');
        verificarContaCartaoGlobal();
      }
    }

    function popularSelectsAbaCartao(dados) {
      if (!dados) return;
      const selCartao = document.getElementById('global-cartao-id');
      const selContaDest = document.getElementById('global-cartao-conta-destino');
      const selCat = document.getElementById('global-cartao-categoria');

      if (selCartao && dados.cartoes) {
        selCartao.innerHTML = dados.cartoes.map((c, i) => {
          return `<option value="${c.id}" data-fech="${c.dia_fechamento || 1}" data-venc="${c.dia_vencimento || 7}" data-titular="${c.titular || 'Carlos'}" ${i === 0 ? 'selected' : ''}>💳 ${c.nome} (•••• ${c.ultimos_digitos || '0000'})</option>`;
        }).join('');
      }

      if (selContaDest && dados.contas) {
        selContaDest.innerHTML = dados.contas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 0 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
      }

      if (selCat && dados.categorias_despesa) {
        selCat.innerHTML = dados.categorias_despesa.map(cat => {
          return `<option value="${cat}">${cat}</option>`;
        }).join('');
      }
    }

    function definirResponsavelCartaoAba(resp) {
      const hidden = document.getElementById('global-cartao-responsavel');
      if (hidden) hidden.value = resp;

      const botoes = document.querySelectorAll('#grid-cartao-aba-responsavel button');
      botoes.forEach(btn => {
        if (btn.getAttribute('data-resp-cartao') === resp) {
          btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-bold transition cursor-pointer bg-orange-500 text-white shadow-sm border border-orange-600';
        } else {
          btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-700';
        }
      });
    }

    function atualizarPreviaFaturaAbaCartao() {
      const selCartao = document.getElementById('global-cartao-id');
      const inputData = document.getElementById('global-cartao-data');
      const opt = selCartao?.selectedOptions ? selCartao.selectedOptions[0] : null;

      if (opt) {
        const diaVenc = parseInt(opt.dataset.venc || '7', 10);
        const diaFech = parseInt(opt.dataset.fech || '1', 10);
        let dt = new Date();
        if (inputData && inputData.value) {
          const parts = inputData.value.split('-');
          if (parts.length === 3) {
            dt = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
          }
        }
        const diaCompra = dt.getDate();
        const mes = dt.getMonth();
        const ano = dt.getFullYear();

        let mesAtual = mes;
        let anoAtual = ano;
        if (diaCompra >= diaFech) {
          mesAtual += 1;
        }
        const dtAtual = new Date(anoAtual, mesAtual, Math.min(diaVenc, 28));
        const dtProx = new Date(anoAtual, mesAtual + 1, Math.min(diaVenc, 28));

        const fmt = (d) => `${String(diaVenc).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`;

        const lblAtual = document.getElementById('global-cartao-fatura-atual-venc-aba');
        const lblProx = document.getElementById('global-cartao-fatura-proxima-venc-aba');
        if (lblAtual) lblAtual.textContent = `Venc: ${fmt(dtAtual)}`;
        if (lblProx) lblProx.textContent = `Venc: ${fmt(dtProx)}`;
      }
    }

    function alternarToggleJurosCartao() {
      const toggle = document.getElementById('global-cartao-toggle-juros');
      const blocoJuros = document.getElementById('bloco-cartao-campos-juros');
      const blocoSimples = document.getElementById('bloco-cartao-valor-simples');
      const inpSimples = document.getElementById('global-cartao-valor-simples');
      const inpLiq = document.getElementById('global-cartao-valor-liquido');
      const inpJuros = document.getElementById('global-cartao-juros');
      const inpTotal = document.getElementById('global-cartao-total-fatura');

      if (toggle && toggle.checked) {
        if (blocoSimples) blocoSimples.classList.add('hidden');
        if (blocoJuros) blocoJuros.classList.remove('hidden');
        const vSimp = parseMoedaBR(inpSimples?.value || '0');
        if (vSimp > 0 && parseMoedaBR(inpLiq?.value || '0') === 0) {
          inpLiq.value = inpSimples.value;
          if (parseMoedaBR(inpJuros?.value || '0') === 0) {
            inpJuros.value = '0,00';
          }
          calcularValoresAbaCartao('liquido');
        }
      } else {
        if (blocoJuros) blocoJuros.classList.add('hidden');
        if (blocoSimples) blocoSimples.classList.remove('hidden');
        const vTot = parseMoedaBR(inpTotal?.value || '0');
        if (vTot > 0 && inpSimples) {
          inpSimples.value = inpTotal.value;
        }
        calcularValoresAbaCartao('simples');
      }
    }

    function alternarCreditoReceitaCartao() {
      const chk = document.getElementById('global-cartao-creditar-receita');
      const wrap = document.getElementById('wrap-cartao-conta-destino');
      if (chk && wrap) {
        if (chk.checked) wrap.classList.remove('hidden');
        else wrap.classList.add('hidden');
      }
    }

    function formatarMoedaParaInput(num) {
      if (isNaN(num)) return '0,00';
      return Number(num).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function calcularValoresAbaCartao(origem) {
      const toggle = document.getElementById('global-cartao-toggle-juros');
      const inpSimples = document.getElementById('global-cartao-valor-simples');
      const inpLiq = document.getElementById('global-cartao-valor-liquido');
      const inpJuros = document.getElementById('global-cartao-juros');
      const inpTotal = document.getElementById('global-cartao-total-fatura');
      const parcelas = parseInt(document.getElementById('global-cartao-parcelas')?.value || '1', 10);
      const labelPrevia = document.getElementById('global-cartao-previa-parcelas-aba');

      let vLiq = 0;
      let vJuros = 0;
      let vTotal = 0;

      if (!toggle || !toggle.checked) {
        vTotal = parseMoedaBR(inpSimples?.value || '0');
        vLiq = vTotal;
        vJuros = 0;
      } else {
        vLiq = parseMoedaBR(inpLiq?.value || '0');
        vJuros = parseMoedaBR(inpJuros?.value || '0');
        vTotal = parseMoedaBR(inpTotal?.value || '0');

        if (origem === 'liquido') {
          if (vJuros > 0) {
            vTotal = Math.round((vLiq + vJuros) * 100) / 100;
            inpTotal.value = formatarMoedaParaInput(vTotal);
          } else if (vTotal > vLiq) {
            vJuros = Math.round((vTotal - vLiq) * 100) / 100;
            inpJuros.value = formatarMoedaParaInput(vJuros);
          } else {
            vTotal = vLiq;
            inpTotal.value = formatarMoedaParaInput(vTotal);
          }
        } else if (origem === 'juros') {
          vTotal = Math.round((vLiq + vJuros) * 100) / 100;
          inpTotal.value = formatarMoedaParaInput(vTotal);
        } else if (origem === 'total') {
          if (vLiq > 0) {
            vJuros = Math.max(0, Math.round((vTotal - vLiq) * 100) / 100);
            inpJuros.value = formatarMoedaParaInput(vJuros);
          } else if (vJuros > 0) {
            vLiq = Math.max(0, Math.round((vTotal - vJuros) * 100) / 100);
            inpLiq.value = formatarMoedaParaInput(vLiq);
          } else {
            vLiq = vTotal;
            inpLiq.value = formatarMoedaParaInput(vLiq);
          }
        }
      }

      if (labelPrevia) {
        const valParc = (vTotal / parcelas).toFixed(2);
        const valParcFmt = parseFloat(valParc).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        const valTotFmt = vTotal.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });

        if (parcelas === 1) {
          labelPrevia.textContent = `1x de ${valParcFmt} (À vista)`;
        } else {
          labelPrevia.textContent = `${parcelas}x de ${valParcFmt} (Total: ${valTotFmt})`;
        }
      }
    }

    let listaRecorrenciasCacheGlobal = [];

    async function carregarRecorrenciasAtivasGlobal(abrirAutomatico = false) {
      try {
        const res = await fetch('/api/recorrencias/listar');
        const data = await res.json();
        if (data.sucesso && Array.isArray(data.recorrencias)) {
          listaRecorrenciasCacheGlobal = data.recorrencias;
          renderizarListaRecorrenciasGlobal();
          const badgeTot = document.getElementById('badge-total-recorrencias-ativas');
          if (badgeTot) badgeTot.textContent = `${data.recorrencias.length} ativas`;
        }
      } catch (err) {
        console.error('Erro ao carregar recorrencias ativas:', err);
      }
      if (abrirAutomatico) {
        const p = document.getElementById('painel-lista-recorrencias-global');
        if (p) p.classList.remove('hidden');
      }
    }

    function renderizarListaRecorrenciasGlobal() {
      const container = document.getElementById('container-itens-recorrencias-global');
      if (!container) return;
      if (!listaRecorrenciasCacheGlobal || listaRecorrenciasCacheGlobal.length === 0) {
        container.innerHTML = '<div class="p-3 text-center text-slate-400 text-xs">Nenhuma despesa recorrente encontrada.</div>';
        return;
      }

      container.innerHTML = listaRecorrenciasCacheGlobal.map(r => {
        const fmtVal = Number(r.valor || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        const venc = r.proximo_vencimento || 'Mensal';
        const qtd = r.qtd_futuras ? `${r.qtd_futuras} ocorrências` : 'Ativa';
        const descEsc = (r.descricao || '').replace(/'/g, "\'");
        const catEsc = (r.categoria || 'Moradia/Contas').replace(/'/g, "\'");
        const contaEsc = (r.conta || '').replace(/'/g, "\'");
        const diaNum = venc.includes('-') ? parseInt(venc.split('-')[2], 10) : 10;
        const iconeSvg = r.icone_arquivo || 'banco_default.svg';
        return `
          <div class="flex items-center justify-between p-2 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-xs hover:border-emerald-500/50 transition">
            <div class="flex items-center gap-2 min-w-0">
              <img src="/static/img/bancos/${iconeSvg}" onerror="this.onerror=null; this.src='/static/img/bancos/banco_default.svg'" class="w-4 h-4 object-contain inline-block shrink-0" alt="" />
              <div class="truncate">
                <div class="font-bold text-slate-900 dark:text-white truncate">${r.descricao}</div>
                <div class="text-[10px] text-slate-500 truncate">${r.categoria} • ${venc} • ${qtd}</div>
              </div>
            </div>
            <div class="flex items-center gap-2 shrink-0 ml-2">
              <span class="font-black text-rose-500 text-xs">${fmtVal}</span>
              <button type="button" onclick="preencherRecorrenciaGlobal('${descEsc}', '${catEsc}', ${r.valor}, ${diaNum}, '${contaEsc}')"
                      class="px-2 py-1 rounded-lg bg-emerald-500/10 hover:bg-emerald-500 text-emerald-600 hover:text-white text-[10px] font-bold transition cursor-pointer"
                      title="Preencher dados no formulário">
                Usar
              </button>
            </div>
          </div>
        `;
      }).join('');
    }

    function alternarModoConsultaRecorrenciasGlobal() {
      const painel = document.getElementById('painel-lista-recorrencias-global');
      const btn = document.getElementById('btn-toggle-consulta-recorr');
      if (!painel) return;
      if (painel.classList.contains('hidden')) {
        painel.classList.remove('hidden');
        if (btn) btn.textContent = '✕ Ocultar Consulta';
        carregarRecorrenciasAtivasGlobal(true);
      } else {
        painel.classList.add('hidden');
        if (btn) btn.textContent = '📋 Consultar Recorrências Ativas';
      }
    }

    function preencherRecorrenciaGlobal(desc, cat, valor, dia, conta = '') {
      if (conta) {
        const selConta = document.getElementById('global-select-conta');
        if (selConta) {
          for (let opt of selConta.options) {
            if (opt.textContent.trim().toLowerCase() === conta.trim().toLowerCase() || opt.value === String(conta)) {
              selConta.value = opt.value;
              break;
            }
          }
        }
      }
      document.getElementById('global-input-descricao').value = desc;
      const selCat = document.getElementById('global-select-categoria');
      if (selCat) {
        if (!Array.from(selCat.options).some(o => o.value === cat)) {
          const opt = document.createElement('option');
          opt.value = cat;
          opt.textContent = cat;
          selCat.appendChild(opt);
        }
        selCat.value = cat;
      }
      const inpVal = document.getElementById('global-input-valor');
      if (inpVal && valor > 0) {
        inpVal.value = Number(valor).toFixed(2).replace('.', ',');
        aplicarMascaraMoedaGlobal(inpVal);
      }
      const inpDia = document.getElementById('global-input-dia-venc');
      if (inpDia && dia > 0) {
        inpDia.value = dia;
      }
      const painel = document.getElementById('painel-lista-recorrencias-global');
      const btn = document.getElementById('btn-toggle-consulta-recorr');
      if (painel) painel.classList.add('hidden');
      if (btn) btn.textContent = '📋 Consultar Recorrências Ativas';
    }

    function aplicarMascaraMoedaGlobal(input) {
      let v = input.value.replace(/\D/g, '');
      v = (v / 100).toFixed(2) + '';
      v = v.replace('.', ',');
      v = v.replace(/(\d)(?=(\d{3})+(?!\d))/g, '$1.');
      input.value = v;
      if (typeof atualizarPreviaCartaoGlobal === 'function') {
        atualizarPreviaCartaoGlobal();
      }
    }

    
    function definirResponsavelGlobal(val) {
      const inputResp = document.getElementById('global-select-cartao-responsavel');
      const inputOutro = document.getElementById('global-responsavel-outro');
      const container = document.getElementById('grid-global-responsavel');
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
          btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border border-emerald-600 shadow-sm';
        } else {
          btn.className = 'flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700 hover:border-slate-300 dark:hover:border-slate-600';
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

    function verificarContaCartaoGlobal() {
      const selConta = document.getElementById('global-select-conta');
      const blocoCartao = document.getElementById('bloco-campos-cartao-global');
      const blocoStatus = document.getElementById('bloco-status-pagamento');
      const checkPago = document.getElementById('global-check-pago');
      if (!selConta || !blocoCartao) return;

      const val = (selConta.value || '').trim();
      const isCartao = val.startsWith('cartao_');

      if (abaAtualGlobal === 'despesa' && isCartao) {
        blocoCartao.classList.remove('hidden');
        if (blocoStatus) blocoStatus.classList.add('hidden');
        if (checkPago) checkPago.checked = false; // Compra no cartão cai na fatura em aberto

        // Seta responsável sugerido se o cartão tiver titular
        const opt = selConta.selectedOptions ? selConta.selectedOptions[0] : null;
        if (opt && opt.dataset.titular) {
          let titSugerido = (opt.dataset.titular || '').trim();
          if (titSugerido.toLowerCase() === 'aparecida') titSugerido = 'Carlos';
          definirResponsavelGlobal(titSugerido || 'Carlos');
        }

        atualizarPreviaCartaoGlobal();
      } else {
        blocoCartao.classList.add('hidden');
        if (abaAtualGlobal === 'despesa' || abaAtualGlobal === 'receita') {
          if (blocoStatus) blocoStatus.classList.remove('hidden');
        }
      }
    }

    function atualizarPreviaCartaoGlobal() {
      const selConta = document.getElementById('global-select-conta');
      const inputValor = document.getElementById('global-input-valor');
      const selectParcelas = document.getElementById('global-select-cartao-parcelas');
      const labelPrevia = document.getElementById('global-cartao-previa-parcelas');
      const inputData = document.getElementById('global-input-data');
      if (!selConta || !inputValor || !selectParcelas || !labelPrevia) return;

      const rawVal = inputValor.value.replace(/[^0-9,-]+/g, '').replace(',', '.');
      const valor = parseFloat(rawVal) || 0;
      const parcelas = parseInt(selectParcelas.value || '1', 10);

      const valParc = (valor / parcelas).toFixed(2);
      const valParcFmt = parseFloat(valParc).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
      const valTotFmt = valor.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });

      if (parcelas === 1) {
        labelPrevia.textContent = `1x de ${valParcFmt} (À vista)`;
      } else {
        labelPrevia.textContent = `${parcelas}x de ${valParcFmt} (Total: ${valTotFmt})`;
      }

      // Calcula datas de vencimento da fatura
      const opt = selConta.selectedOptions ? selConta.selectedOptions[0] : null;
      if (opt) {
        const diaVenc = parseInt(opt.dataset.venc || '7', 10);
        let dt = new Date();
        if (inputData && inputData.value) {
          const parts = inputData.value.split('-');
          if (parts.length === 3) {
            dt = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
          }
        }
        const mes = dt.getMonth();
        const ano = dt.getFullYear();

        const dtAtual = new Date(ano, mes, Math.min(diaVenc, 28));
        const dtProx = new Date(ano, mes + 1, Math.min(diaVenc, 28));

        const fmt = (d) => `${String(diaVenc).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`;

        const lblAtual = document.getElementById('global-cartao-fatura-atual-venc');
        const lblProx = document.getElementById('global-cartao-fatura-proxima-venc');
        if (lblAtual) lblAtual.textContent = `Vencimento: ${fmt(dtAtual)}`;
        if (lblProx) lblProx.textContent = `Vencimento: ${fmt(dtProx)}`;
      }
    }

    async function submeterTransacaoGlobal(e) {
      e.preventDefault();
      const btn = document.getElementById('global-btn-submit');
      btn.disabled = true;
      btn.textContent = 'Salvando...';

      const tipo = abaAtualGlobal;
      const valorStr = document.getElementById('global-input-valor').value.replace(/\./g, '').replace(',', '.');
      const valor = parseFloat(valorStr) || 0;
      const data = document.getElementById('global-input-data').value;
      const desc = document.getElementById('global-input-descricao').value.trim();

      try {
        if (tipo === 'transferencia') {
          const origId = document.getElementById('global-select-origem').value;
          const destId = document.getElementById('global-select-destino').value;
          const fd = new FormData();
          fd.append('conta_origem_id', origId);
          fd.append('conta_destino_id', destId);
          fd.append('valor', valor);
          fd.append('data', data);
          fd.append('descricao', desc);

          const res = await fetch('/api/transferencias', { method: 'POST', body: fd });
          const json = await res.json();
          if (json.sucesso) {
            showToast('Transferência Realizada', json.mensagem);
            fecharModalSemConfirmacao();
            setTimeout(() => location.reload(), 1200);
          } else {
            showToast('Erro na Transferência', json.erro || 'Falha ao transferir', true);
          }
        } else if (tipo === 'recorrencia') {
          const cat = document.getElementById('global-select-categoria').value;
          const conta = document.getElementById('global-select-conta').value;
          const diaVenc = document.getElementById('global-input-dia-venc').value;
          const meses = document.getElementById('global-select-meses-duracao').value;

          const fd = new FormData();
          fd.append('descricao', desc);
          fd.append('categoria', cat);
          fd.append('valor', valor);
          fd.append('conta', conta);
          fd.append('dia_vencimento', diaVenc);
          fd.append('meses_duracao', meses);
          fd.append('data_inicio', data);

          const res = await fetch('/api/recorrencias', { method: 'POST', body: fd });
          const json = await res.json();
          if (json.sucesso) {
            showToast('Recorrência Salva', json.mensagem);
            fecharModalSemConfirmacao();
            setTimeout(() => location.reload(), 1200);
          } else {
            showToast('Erro ao Salvar', json.erro || 'Falha ao salvar', true);
          }
        } else if (tipo === 'cartao') {
          const cartaoId = document.getElementById('global-cartao-id')?.value;
          const descCartao = document.getElementById('global-cartao-descricao')?.value.trim();
          const dataCartao = document.getElementById('global-cartao-data')?.value;
          const catCartao = document.getElementById('global-cartao-categoria')?.value;
          const subcatCartao = document.getElementById('global-cartao-subcategoria')?.value.trim();
          const respCartao = document.getElementById('global-cartao-responsavel')?.value;
          const parcCartao = parseInt(document.getElementById('global-cartao-parcelas')?.value || '1', 10);

          if (!descCartao) {
            showToast('Atenção', 'Informe a descrição da compra no cartão.', true);
            btn.disabled = false;
            btn.textContent = 'Salvar Transação';
            return;
          }

          let faturaDestino = 'atual';
          const rFaturas = document.getElementsByName('global_cartao_fatura_destino');
          for (let r of rFaturas) {
            if (r.checked) { faturaDestino = r.value; break; }
          }

          const toggleJuros = document.getElementById('global-cartao-toggle-juros')?.checked;
          let valBase = 0;
          let valJuros = 0;
          let valTotalFatura = 0;
          let creditarReceita = false;
          let contaDestinoId = null;

          if (!toggleJuros) {
            valTotalFatura = parseMoedaBR(document.getElementById('global-cartao-valor-simples')?.value);
            valBase = valTotalFatura;
            valJuros = 0;
          } else {
            const vLiq = parseMoedaBR(document.getElementById('global-cartao-valor-liquido')?.value);
            const vJur = parseMoedaBR(document.getElementById('global-cartao-juros')?.value);
            const vTot = parseMoedaBR(document.getElementById('global-cartao-total-fatura')?.value);

            valBase = vLiq > 0 ? vLiq : (vTot - vJur);
            valJuros = vJur;
            valTotalFatura = vTot > 0 ? vTot : (valBase + valJuros);

            creditarReceita = document.getElementById('global-cartao-creditar-receita')?.checked;
            if (creditarReceita) {
              contaDestinoId = parseInt(document.getElementById('global-cartao-conta-destino')?.value, 10);
            }
          }

          if (valTotalFatura <= 0) {
            showToast('Atenção', 'Informe o valor da compra no cartão.', true);
            btn.disabled = false;
            btn.textContent = 'Salvar Transação';
            return;
          }

          const payload = {
            cartao_id: parseInt(cartaoId, 10),
            descricao: descCartao,
            valor: valBase,
            juros: valJuros,
            total_fatura: valTotalFatura,
            data_compra: dataCartao,
            categoria: catCartao,
            subcategoria: subcatCartao,
            responsavel: respCartao,
            parcelas: parcCartao,
            fatura_destino: faturaDestino,
            creditar_receita: creditarReceita,
            conta_destino_id: contaDestinoId,
            descricao_receita: `Empréstimo Pix Cartão - ${descCartao}`,
            categoria_receita: 'Empréstimo / Aporte'
          };

          const res = await fetch('/api/cartoes/compras', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });
          const json = await res.json();
          if (json.sucesso) {
            showToast('Compra no Cartão Registrada', json.mensagem);
            fecharModalSemConfirmacao();
            setTimeout(() => location.reload(), 1200);
          } else {
            showToast('Erro ao Salvar Compra', json.erro || 'Falha ao processar.', true);
          }
          return;
        } else if (tipo === 'pagaleve') {
          const titular = document.getElementById('global-select-pl-titular').value;
          const parcelas = document.getElementById('global-select-pl-parcelas').value;

          const fd = new FormData();
          fd.append('descricao', desc);
          fd.append('valor_original', valor);
          fd.append('data_compra', data);
          fd.append('titular', titular);
          fd.append('total_parcelas', parcelas);

          const res = await fetch('/api/pagaleve/salvar', { method: 'POST', body: fd });
          const json = await res.json();
          if (json.sucesso) {
            showToast('Paga Leve Registrado', json.mensagem || 'Compra parcelada com sucesso!');
            fecharModalSemConfirmacao();
            setTimeout(() => location.reload(), 1200);
          } else {
            showToast('Erro no Paga Leve', json.erro || 'Falha ao registrar compra', true);
          }
        } else {
          // Despesa ou Receita normal
          const cat = document.getElementById('global-select-categoria').value;
          const conta = document.getElementById('global-select-conta').value;
          const pago = document.getElementById('global-check-pago').checked ? 1 : 0;
          const chkSplit = document.getElementById('global-check-split');

          const fd = new FormData();
          fd.append('data', data);
          fd.append('tipo', tipo);
          fd.append('valor', valor);
          fd.append('descricao', desc);
          fd.append('categoria', cat);
          fd.append('pago', pago);

          if (tipo === 'despesa' && chkSplit && chkSplit.checked) {
            const c1 = document.getElementById('global-select-split-conta-1')?.value || '1';
            const c2 = document.getElementById('global-select-split-conta-2')?.value || '2';
            const v1Str = document.getElementById('global-input-split-valor-1')?.value || '0';
            const v2Str = document.getElementById('global-input-split-valor-2')?.value || '0';
            const v1 = parseFloat(v1Str.replace(/\./g, '').replace(',', '.')) || 0;
            const v2 = parseFloat(v2Str.replace(/\./g, '').replace(',', '.')) || 0;

            if (v1 <= 0 || v2 <= 0) {
              showToast('Atenção', 'Informe valores válidos para ambas as contas no pagamento dividido.', true);
              btn.disabled = false;
              btn.textContent = 'Salvar Transação';
              return;
            }
            if (Math.abs((v1 + v2) - valor) > 0.01) {
              showToast('Atenção', `A soma (R$ ${(v1+v2).toFixed(2)}) deve ser igual ao valor total da despesa (R$ ${valor.toFixed(2)}).`, true);
              btn.disabled = false;
              btn.textContent = 'Salvar Transação';
              return;
            }

            fd.append('split_pagamento', '1');
            fd.append('conta', c1);
            fd.append('conta_2', c2);
            fd.append('valor_1', v1.toFixed(2));
            fd.append('valor_2', v2.toFixed(2));
          } else {
            fd.append('split_pagamento', '0');
            fd.append('conta', conta);
          }

          if (conta.startsWith('cartao_')) {
            const parcelas = document.getElementById('global-select-cartao-parcelas').value;
            const resp = document.getElementById('global-select-cartao-responsavel').value;
            let faturaDestino = 'atual';
            const rFatura = document.getElementsByName('global_fatura_destino');
            for (let r of rFatura) {
              if (r.checked) { faturaDestino = r.value; break; }
            }
            fd.append('parcelas', parcelas);
            fd.append('responsavel', resp);
            fd.append('fatura_destino', faturaDestino);
          }

          const res = await fetch('/api/lancamentos', { method: 'POST', body: fd });
          const json = await res.json();
          if (json.sucesso) {
            showToast('Transação Salva', json.mensagem);
            fecharModalSemConfirmacao();
            setTimeout(() => location.reload(), 1200);
          } else {
            showToast('Erro ao Salvar', json.erro || 'Falha ao salvar', true);
          }
        }
      } catch (err) {
        showToast('Erro de Conexão', err.message, true);
      } finally {
        btn.disabled = false;
        btn.textContent = 'Salvar Transação';
      }
    }

    function fecharModalSemConfirmacao() {
      const modal = document.getElementById('modal-transacao-global');
      if (modal) modal.classList.add('hidden');
      document.getElementById('form-transacao-global').reset();
    }

    function verificarAutoAberturaModal() {
      const urlParams = new URLSearchParams(window.location.search);
      const modalAba = urlParams.get('modal_aba');
      if (modalAba) {
        setTimeout(async () => {
          await abrirModalTransacaoGlobal(modalAba);
          if (urlParams.get('simular_juros') === '1') {
            const toggle = document.getElementById('global-cartao-toggle-juros');
            if (toggle && !toggle.checked) {
              toggle.checked = true;
              alternarToggleJurosCartao();
            }
            const inpDesc = document.getElementById('global-cartao-descricao');
            if (inpDesc) inpDesc.value = 'Empréstimo Pix Emergencial';
            const inpLiq = document.getElementById('global-cartao-valor-liquido');
            if (inpLiq) inpLiq.value = '100,00';
            const inpJur = document.getElementById('global-cartao-juros');
            if (inpJur) inpJur.value = '14,25';
            calcularValoresAbaCartao('juros');
          }
        }, 100);
      }
    }

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', verificarAutoAberturaModal);
    } else {
      verificarAutoAberturaModal();
    }
  