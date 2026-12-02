import sys

# 1. Update templates/base.html
with open('templates/base.html', 'r', encoding='utf-8') as f:
    base = f.read()

# FAB button
alvo_fab = '''      <button id="btn-fab-global" type="button" onclick="alternarMenuGlobalTransacoes(event)"
              aria-label="Nova transação (+)" title="Nova transação (+)"
              class="group relative flex items-center justify-center w-11 h-11 sm:w-12 sm:h-12 rounded-full bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white shadow-lg shadow-emerald-600/30 hover:shadow-emerald-600/50 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:ring-offset-2 dark:focus:ring-offset-slate-900 cursor-pointer">
        <svg class="w-5 h-5 sm:w-6 sm:h-6 transition-transform duration-200 group-hover:rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4v16m8-8H4"></path>
        </svg>
      </button>'''

subst_fab = '''      <button id="btn-fab-global" type="button" onclick="alternarMenuGlobalTransacoes(event)"
              aria-label="Nova transação (+)" title="Nova transação (+)"
              class="group relative flex items-center justify-center w-11 h-11 rounded-full bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white shadow-lg shadow-emerald-600/30 hover:shadow-emerald-600/50 transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:ring-offset-2 dark:focus:ring-offset-slate-900 cursor-pointer">
        <svg class="w-5 h-5 transition-transform duration-200 group-hover:rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4v16m8-8H4"></path>
        </svg>
      </button>'''

assert alvo_fab in base, 'Alvo FAB não encontrado'
base = base.replace(alvo_fab, subst_fab, 1)

# Botão IA Konos e janela do chat
alvo_chat = '''    <!-- 2. BOTÃO IA (OIKOS ASSISTENTE) - DISCRETO, ABAIXO DO "+" -->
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
          <!-- Indicador de Digitando / Pensando -->
          <div id="oikos-chat-typing" class="hidden flex gap-2 items-center text-slate-400 text-xs py-1">
            <div class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-xs font-bold shrink-0">
              🤖
            </div>
            <div class="bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700/60 rounded-2xl rounded-tl-none px-3.5 py-1.5 flex items-center gap-2 shadow-sm text-slate-500 dark:text-slate-400">
              <span class="inline-flex gap-1 items-center">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce"></span>
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.2s]"></span>
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.4s]"></span>
              </span>
              <span class="text-[11px] font-medium text-slate-600 dark:text-slate-300">Assistente pensando...</span>
            </div>
          </div>
        </div>
        <!-- Input do Chat -->
        <form id="oikos-chat-form" onsubmit="enviarMensagemOikosChat(event)" class="p-2.5 border-t border-slate-200 dark:border-slate-800 flex items-center gap-1.5 shrink-0 bg-slate-50 dark:bg-slate-950/60">
          <input type="text" id="oikos-chat-input" placeholder="Pergunte sobre seus saldos, metas..." class="flex-1 px-3 py-2 rounded-xl text-xs bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-emerald-500">
          <button type="submit" id="oikos-chat-send-btn" class="p-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white transition active:scale-95 cursor-pointer" aria-label="Enviar mensagem">
            <span id="oikos-chat-btn-icon">➤</span>
          </button>
        </form>
      </div>
    </div>'''

subst_chat = '''    <!-- 2. BOTÃO IA (KONOS • MORDOMO DA OIKONOMIA) - DISCRETO & COMPACTO -->
    <div id="oikos-chat-container" class="relative pointer-events-auto">
      <button id="oikos-chat-toggle-btn" onclick="toggleOikosChat()"
              aria-label="Konos • Seu Mordomo Financeiro" title="Konos • Seu Mordomo Financeiro"
              class="group relative flex items-center justify-center w-9 h-9 sm:w-10 sm:h-10 rounded-full bg-slate-800 hover:bg-slate-700 active:scale-95 text-emerald-400 border border-slate-700/80 shadow-md hover:shadow-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-emerald-400 focus:ring-offset-2 dark:focus:ring-offset-slate-900 cursor-pointer">
        <span class="text-sm sm:text-base group-hover:rotate-12 transition-transform duration-200">🎩</span>
        <!-- Indicador Pulsante Online -->
        <span class="absolute top-0 right-0 flex h-2.5 w-2.5">
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
          <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500 border border-slate-900"></span>
        </span>
      </button>

      <!-- Janela Modal do Chat (Abre acima) -->
      <div id="oikos-chat-window" class="hidden absolute bottom-full mb-2 right-0 w-[calc(100vw-2rem)] sm:w-96 max-w-[400px] h-[500px] max-h-[75vh] flex flex-col rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 bg-white/95 dark:bg-slate-900/95 backdrop-blur-xl overflow-hidden transition-all duration-300 z-50">
        <!-- Cabeçalho do Chat -->
        <div class="px-4 py-3 bg-slate-100 dark:bg-slate-800/80 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between shrink-0">
          <div class="flex items-center gap-2.5">
            <div class="w-7 h-7 rounded-full bg-emerald-600 flex items-center justify-center text-white text-sm shadow-sm">
              🎩
            </div>
            <div>
              <h4 class="text-xs font-bold text-slate-800 dark:text-white">Konos</h4>
              <p class="text-[10px] text-emerald-600 dark:text-emerald-400 font-medium">Seu Mordomo Financeiro</p>
            </div>
          </div>
          <button onclick="toggleOikosChat()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white p-1 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 transition" aria-label="Fechar Konos">
            ✕
          </button>
        </div>
        <!-- Mensagens do Chat -->
        <div id="oikos-chat-messages" class="flex-1 p-3 overflow-y-auto space-y-3 text-xs custom-scroll">
          <div class="flex items-start gap-2">
            <div class="w-6 h-6 rounded-full bg-emerald-600/20 text-emerald-600 flex items-center justify-center text-xs shrink-0 mt-0.5">🎩</div>
            <div class="bg-slate-100 dark:bg-slate-800 p-2.5 rounded-2xl rounded-tl-none border border-slate-200 dark:border-slate-700/60 text-slate-700 dark:text-slate-200 max-w-[85%]">
              Olá, Carlos! Sou o Konos, seu mordomo financeiro da Oikonomia. Ao seu dispor para organizar suas contas, registrar corridas ou simular decisões.
            </div>
          </div>
          <!-- Indicador de Digitando / Pensando -->
          <div id="oikos-chat-typing" class="hidden flex gap-2 items-center text-slate-400 text-xs py-1">
            <div class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-xs font-bold shrink-0">
              🎩
            </div>
            <div class="bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700/60 rounded-2xl rounded-tl-none px-3.5 py-1.5 flex items-center gap-2 shadow-sm text-slate-500 dark:text-slate-400">
              <span class="inline-flex gap-1 items-center">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce"></span>
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.2s]"></span>
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.4s]"></span>
              </span>
              <span class="text-[11px] font-medium text-slate-600 dark:text-slate-300">Konos pensando...</span>
            </div>
          </div>
        </div>
        <!-- Input do Chat -->
        <form id="oikos-chat-form" onsubmit="enviarMensagemOikosChat(event)" class="p-2.5 border-t border-slate-200 dark:border-slate-800 flex items-center gap-1.5 shrink-0 bg-slate-50 dark:bg-slate-950/60">
          <input type="text" id="oikos-chat-input" placeholder="Peça ao Konos: 'Lancei 50 no MP', 'Saldos hoje'..." class="flex-1 px-3 py-2 rounded-xl text-xs bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-emerald-500">
          <button type="submit" id="oikos-chat-send-btn" class="p-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white transition active:scale-95 cursor-pointer" aria-label="Enviar mensagem">
            <span id="oikos-chat-btn-icon">➤</span>
          </button>
        </form>
      </div>
    </div>'''

assert alvo_chat in base, 'Alvo Chat não encontrado'
base = base.replace(alvo_chat, subst_chat, 1)

# Toast e mensagens do Konos no JS de base.html
base = base.replace("showToast('Assistente Oikos', 'Ação registrada com sucesso!');", "showToast('Konos', 'Ação registrada com sucesso!');")
base = base.replace("conectar com o assistente.", "conectar com o Konos.")

with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write(base)

print('SUCCESS: templates/base.html atualizado!')

# 2. Update web_app.py system_instruction
with open('web_app.py', 'r', encoding='utf-8') as f:
    web = f.read()

alvo_sys = 'Você é o Assistente Inteligente do Oikos, o ecossistema familiar de finanças e central de motorista de aplicativo.'
subst_sys = 'Você é o Konos, o mordomo financeiro da Oikonomia (o ecossistema financeiro familiar e operacional de Carlos e família).'

assert alvo_sys in web, 'Alvo system_instruction não encontrado'
web = web.replace(alvo_sys, subst_sys, 1)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(web)

print('SUCCESS: web_app.py atualizado!')

