with open('templates/base.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Remove the old chat container block around pos_chat
pos_chat_comment = content.find('<!-- BOTÃO E MODAL DO CHAT INTELIGENTE (OIKOS IA) -->')
if pos_chat_comment != -1:
    pos_chat_end = content.find('</form>\n    </div>\n  </div>', pos_chat_comment)
    if pos_chat_end != -1:
        pos_chat_end += len('</form>\n    </div>\n  </div>')
        # Remove old chat container
        content = content[:pos_chat_comment] + content[pos_chat_end:]
        print("Chat container antigo removido da posição intermediária!")
    else:
        print("Não achou fim do chat antigo")
else:
    print("Comentário do chat não encontrado")

# 2. Replace the old FAB block at the bottom with the unified column
pos_fab_comment = content.find('<!-- [ BOTÃO GLOBAL "+" FLUTUANTE & MENU DE TRANSAÇÕES ]')
if pos_fab_comment != -1:
    # Find up to where modal-transacao-global begins
    pos_modal = content.find('<!-- ===================================================================== -->\n  <!-- [ MODAL GLOBAL DE TRANSAÇÕES (NOVA DESPESA, RECEITA, TRANSF, PL) ]')
    if pos_modal != -1:
        unified_fab_and_chat = """<!-- ===================================================================== -->
  <!-- [ COLUNA FLUTUANTE GLOBAL: AÇÕES RÁPIDAS (+) E ASSISTENTE IA ]          -->
  <!-- ===================================================================== -->
  <div id="coluna-flutuante-global" class="fixed bottom-20 md:bottom-6 right-4 md:right-6 z-40 select-none flex flex-col items-end gap-3 pointer-events-none">

    <!-- 1. BOTÃO FAB "+" FLUTUANTE (ACIMA DO BOTÃO IA) -->
    <div id="container-fab-global" class="relative pointer-events-auto">
      
      <!-- Menu Dropdown Suspenso (Abre para cima e alinhado à direita) -->
      <div id="menu-dropdown-global" class="hidden absolute bottom-full mb-2 right-0 w-64 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-2xl p-2 space-y-1 backdrop-blur-md transition-all duration-200 z-50">
        <div class="px-3 py-1.5 text-[11px] font-bold uppercase tracking-wider text-slate-400 dark:text-slate-500 border-b border-slate-100 dark:border-slate-800 flex items-center justify-between">
          <span>Ações Rápidas</span>
          <span class="text-[10px] text-slate-400 font-mono">ESC</span>
        </div>
        
        <!-- 1. Nova Despesa -->
        <button type="button" onclick="abrirModalTransacaoGlobal('despesa')"
                class="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition cursor-pointer">
          <span class="w-6 h-6 rounded-lg bg-rose-100 dark:bg-rose-900/50 flex items-center justify-center text-rose-600 dark:text-rose-400 text-sm">🔴</span>
          <div class="text-left">
            <div class="font-bold">Nova Despesa</div>
            <div class="text-[10px] text-slate-400 font-normal">Conta ou débito</div>
          </div>
        </button>

        <!-- 2. Nova Receita -->
        <button type="button" onclick="abrirModalTransacaoGlobal('receita')"
                class="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-emerald-600 dark:text-emerald-400 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 transition cursor-pointer">
          <span class="w-6 h-6 rounded-lg bg-emerald-100 dark:bg-emerald-900/50 flex items-center justify-center text-emerald-600 dark:text-emerald-400 text-sm">🟢</span>
          <div class="text-left">
            <div class="font-bold">Nova Receita</div>
            <div class="text-[10px] text-slate-400 font-normal">Entradas externas</div>
          </div>
        </button>

        <!-- 3. Transferência -->
        <button type="button" onclick="abrirModalTransacaoGlobal('transferencia')"
                class="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-sky-600 dark:text-sky-400 hover:bg-sky-50 dark:hover:bg-sky-950/40 transition cursor-pointer">
          <span class="w-6 h-6 rounded-lg bg-sky-100 dark:bg-sky-900/50 flex items-center justify-center text-sky-600 dark:text-sky-400 text-sm">🔄</span>
          <div class="text-left">
            <div class="font-bold">Transferência</div>
            <div class="text-[10px] text-slate-400 font-normal">Entre contas de saldo</div>
          </div>
        </button>

        <!-- 4. Recorrência -->
        <button type="button" onclick="abrirModalTransacaoGlobal('recorrencia')"
                class="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-amber-600 dark:text-amber-400 hover:bg-amber-50 dark:hover:bg-amber-950/40 transition cursor-pointer">
          <span class="w-6 h-6 rounded-lg bg-amber-100 dark:bg-amber-900/50 flex items-center justify-center text-amber-600 dark:text-amber-400 text-sm">🔁</span>
          <div class="text-left">
            <div class="font-bold">Despesa Recorrente</div>
            <div class="text-[10px] text-slate-400 font-normal">Fixar despesas mensais</div>
          </div>
        </button>

        <!-- 5. Paga Leve -->
        <button type="button" onclick="abrirModalTransacaoGlobal('pagaleve')"
                class="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-purple-600 dark:text-purple-400 hover:bg-purple-50 dark:hover:bg-purple-950/40 transition cursor-pointer">
          <span class="w-6 h-6 rounded-lg bg-purple-100 dark:bg-purple-900/50 flex items-center justify-center text-purple-600 dark:text-purple-400 text-sm">⚡</span>
          <div class="text-left">
            <div class="font-bold">Compra Paga Leve</div>
            <div class="text-[10px] text-slate-400 font-normal">Parcelamento em 4x</div>
          </div>
        </button>
      </div>

      <!-- Botão FAB Principal: Apenas "+" com dimensão discreta e área confortável -->
      <button id="btn-fab-global" type="button" onclick="alternarMenuGlobalTransacoes(event)"
              aria-label="Nova transação (+)" title="Nova transação (+)"
              class="group relative flex items-center justify-center w-11 h-11 sm:w-12 sm:h-12 rounded-full bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white shadow-lg shadow-emerald-600/30 hover:shadow-emerald-600/50 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:ring-offset-2 dark:focus:ring-offset-slate-900 cursor-pointer">
        <svg class="w-5 h-5 sm:w-6 sm:h-6 transition-transform duration-200 group-hover:rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4v16m8-8H4"></path>
        </svg>
      </button>
    </div>

    <!-- 2. BOTÃO IA (OIKOS ASSISTENTE) - DISCRETO, ABAIXO DO "+" -->
    <div id="oikos-chat-container" class="relative pointer-events-auto">
      <button id="oikos-chat-toggle-btn" onclick="toggleOikosChat()"
              aria-label="Assistente Inteligente Oikos (IA)" title="Assistente Inteligente Oikos (IA)"
              class="group relative flex items-center justify-center w-11 h-11 sm:w-12 sm:h-12 rounded-full bg-slate-800 hover:bg-slate-700 active:scale-95 text-emerald-400 border border-slate-700/80 shadow-md hover:shadow-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:ring-offset-2 dark:focus:ring-offset-slate-900 cursor-pointer">
        <span class="text-lg sm:text-xl group-hover:rotate-12 transition-transform duration-200">✨</span>
        <!-- Indicador Pulsante Online -->
        <span class="absolute top-0 right-0 flex h-3 w-3">
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
          <span class="relative inline-flex rounded-full h-3 w-3 bg-emerald-500 border-2 border-slate-900"></span>
        </span>
      </button>

      <!-- Janela Modal do Chat (Abre acima) -->
      <div id="oikos-chat-window" class="hidden absolute bottom-full mb-2 right-0 w-[calc(100vw-2rem)] sm:w-96 max-w-[400px] h-[500px] max-h-[75vh] flex flex-col rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 bg-white/95 dark:bg-slate-900/95 backdrop-blur-xl overflow-hidden transition-all duration-300 z-50">
        <!-- Cabeçalho do Chat -->
        <div class="px-4 py-3 bg-slate-100 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between shrink-0">
          <div class="flex items-center gap-2.5">
            <div class="w-7 h-7 rounded-full bg-emerald-600 flex items-center justify-center text-white text-sm shadow-sm">
              ✨
            </div>
            <div>
              <h4 class="text-xs font-bold text-slate-800 dark:text-white">Assistente Oikos</h4>
              <p class="text-[10px] text-emerald-600 dark:text-emerald-400 font-medium">IA Financeira Ativa</p>
            </div>
          </div>
          <button onclick="toggleOikosChat()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white p-1 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition" aria-label="Fechar Assistente">
            ✕
          </button>
        </div>
        <!-- Mensagens do Chat -->
        <div id="oikos-chat-messages" class="flex-1 p-3 overflow-y-auto space-y-3 text-xs custom-scroll">
          <div class="flex items-start gap-2">
            <div class="w-6 h-6 rounded-full bg-emerald-600/20 text-emerald-600 flex items-center justify-center text-xs shrink-0 mt-0.5">✨</div>
            <div class="bg-slate-100 dark:bg-slate-800 p-2.5 rounded-2xl rounded-tl-none border border-slate-200 dark:border-slate-700/60 text-slate-700 dark:text-slate-200 max-w-[85%]">
              Olá, Carlos! Sou a inteligência do Oikos. Como posso te apoiar nas metas de hoje?
            </div>
          </div>
        </div>
        <!-- Input do Chat -->
        <form id="oikos-chat-form" onsubmit="enviarMensagemOikosChat(event)" class="p-2.5 border-t border-slate-200 dark:border-slate-800 flex items-center gap-1.5 shrink-0 bg-slate-50 dark:bg-slate-950/60">
          <input type="text" id="oikos-chat-input" placeholder="Pergunte sobre seus saldos, metas..." class="flex-1 px-3 py-2 rounded-xl text-xs bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-emerald-500">
          <button type="submit" class="p-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white transition active:scale-95 cursor-pointer">
            ➤
          </button>
        </form>
      </div>
    </div>

  </div>

  """
        # Find start of comment
        pos_comment_start = content.rfind('<!-- ===================================================================== -->', 0, pos_fab_comment)
        content = content[:pos_comment_start] + unified_fab_and_chat + content[pos_modal:]
        print("Coluna flutuante unificada instalada com sucesso!")
    else:
        print("pos_modal não encontrado")
else:
    print("pos_fab_comment não encontrado")

with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write(content)

