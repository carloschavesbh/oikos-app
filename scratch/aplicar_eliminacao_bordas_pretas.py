# -*- coding: utf-8 -*-
"""
Aplica:
1. Unificação do canvas e eliminação de bordas pretas / divisórias na barra superior e sidebar (base.html)
2. Estilo de cards e tabela como ilhas brancas suaves sobre o fundo levemente cinza (lancamentos.html)
"""

with open('templates/base.html', 'r', encoding='utf-8') as f:
    base_html = f.read()

# 1. Ajuste do CSS do Header e Sidebar
css_target = """    /* Seamless Canvas - Header e Sidebar fluídos com fundo único */
    html.dark #app-header {
      background-color: #0b0f17 !important;
      border-bottom: 2px solid rgba(16, 185, 129, 0.8) !important; /* Linha de destaque verde esmeralda */
      box-shadow: none !important;
    }

    html.dark #app-sidebar {
      background-color: #0b0f17 !important;
      border-right: 1px solid rgba(15, 23, 42, 0.6) !important; /* Quase imperceptível */
      box-shadow: none !important;
    }"""

css_replacement = """    /* Seamless Canvas - Header e Sidebar fluídos com fundo único */
    html.dark #app-header {
      background-color: #0b0f17 !important;
      border-top: none !important;
      border-left: none !important;
      border-right: none !important;
      border-bottom: 2px solid #10b981 !important; /* Linha de destaque verde esmeralda */
      box-shadow: none !important;
    }

    html.dark #app-sidebar {
      background-color: #0b0f17 !important;
      border: none !important;
      border-right: none !important;
      box-shadow: none !important;
    }

    html:not(.dark) #app-header {
      background-color: #f8fafc !important; /* idêntico ao fundo bg-slate-50 */
      border-top: none !important;
      border-left: none !important;
      border-right: none !important;
      border-bottom: 2px solid #10b981 !important; /* Linha de destaque verde esmeralda */
      box-shadow: none !important;
    }

    html:not(.dark) #app-sidebar {
      background-color: #f8fafc !important; /* idêntico ao fundo bg-slate-50 */
      border: none !important;
      border-right: none !important;
      box-shadow: none !important;
    }"""

assert css_target in base_html, "css_target não encontrado em base.html"
base_html = base_html.replace(css_target, css_replacement)

# Remover 'html:not(.dark) header,' da lista de elementos forçados a #ffffff
header_light_target = """    /* CARDS E CONTAINERS NO MODO CLARO */
    html:not(.dark) header,
    html:not(.dark) .bg-slate-900,"""

header_light_replacement = """    /* CARDS E CONTAINERS NO MODO CLARO */
    html:not(.dark) .bg-slate-900,"""

assert header_light_target in base_html, "header_light_target não encontrado em base.html"
base_html = base_html.replace(header_light_target, header_light_replacement)

# 2. Tag <header id="app-header">
header_tag_target = """  <header id="app-header" aria-label="Cabeçalho Principal"
          class="fixed top-0 left-0 right-0 z-40 h-14 bg-white/95 dark:bg-[#0b0f17] border-b-2 border-slate-200 dark:border-emerald-500/80 backdrop-blur-md px-4 sm:px-6 flex items-center justify-between shadow-none transition-colors">"""

header_tag_replacement = """  <header id="app-header" aria-label="Cabeçalho Principal"
          class="fixed top-0 left-0 right-0 z-40 h-14 bg-slate-50 dark:bg-[#0b0f17] border-b-2 border-emerald-500 px-4 sm:px-6 flex items-center justify-between shadow-none transition-colors">"""

assert header_tag_target in base_html, "header_tag_target não encontrado em base.html"
base_html = base_html.replace(header_tag_target, header_tag_replacement)

# 3. Tag <aside id="app-sidebar">
aside_tag_target = """  <aside id="app-sidebar" aria-label="Navegação Operacional"
         class="fixed top-14 bottom-0 left-0 z-30 bg-white/95 dark:bg-[#0b0f17] border-r border-slate-200 dark:border-slate-900/60 flex flex-col justify-between select-none shadow-none">"""

aside_tag_replacement = """  <aside id="app-sidebar" aria-label="Navegação Operacional"
         class="fixed top-14 bottom-0 left-0 z-30 bg-slate-50 dark:bg-[#0b0f17] border-none flex flex-col justify-between select-none shadow-none">"""

assert aside_tag_target in base_html, "aside_tag_target não encontrado em base.html"
base_html = base_html.replace(aside_tag_target, aside_tag_replacement)

# 4. Rodapé da sidebar (remover border-t e centralizar com p-3)
rodape_target = """    <!-- RODAPÉ DA SIDEBAR: PINO PARA FIXAR / RECOLHER -->
    <div class="p-2 border-t border-slate-200/80 dark:border-slate-900/60">
      <div class="sidebar-nav-item relative group">
        <button id="sidebar-pin-btn" onclick="togglePinSidebar()" type="button"
                class="w-full touch-target flex items-center gap-3 px-3 py-2 rounded-xl text-xs font-semibold text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-slate-800/40 transition cursor-pointer">
          <span class="w-5 h-5 flex items-center justify-center text-sm shrink-0">
            📌
          </span>
          <span id="sidebar-pin-text" class="sidebar-text truncate">Fixar Menu</span>
        </button>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Fixar ou Recolher Barra Lateral
        </div>
      </div>
    </div>"""

rodape_replacement = """    <!-- RODAPÉ DA SIDEBAR: PINO PARA FIXAR / RECOLHER -->
    <div class="p-3 flex justify-center">
      <div class="sidebar-nav-item relative group w-full flex justify-center">
        <button id="sidebar-pin-btn" onclick="togglePinSidebar()" type="button"
                class="touch-target flex items-center justify-center gap-3 px-3 py-2 rounded-xl text-xs font-semibold text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-100 hover:bg-slate-200/50 dark:hover:bg-slate-800/40 transition cursor-pointer w-full">
          <span class="w-5 h-5 flex items-center justify-center text-sm shrink-0">
            📌
          </span>
          <span id="sidebar-pin-text" class="sidebar-text truncate">Fixar Menu</span>
        </button>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Fixar ou Recolher Barra Lateral
        </div>
      </div>
    </div>"""

assert rodape_target in base_html, "rodape_target não encontrado em base.html"
base_html = base_html.replace(rodape_target, rodape_replacement)

with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write(base_html)
print("base.html atualizado com sucesso!")

# -------------------------------------------------------------
# 5. Ajustes em templates/lancamentos.html (ilhas brancas suaves)
# -------------------------------------------------------------
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lanc_html = f.read()

# Barra de Topo
lanc_html = lanc_html.replace(
    'bg-white dark:bg-slate-900/90 border border-slate-200 dark:border-slate-800 rounded-2xl p-2.5 sm:p-3 shadow-xs',
    'bg-white dark:bg-[#131b26] border border-slate-100 dark:border-slate-800/40 rounded-2xl p-2.5 sm:p-3 shadow-sm'
)

# Cards de Saldo
card_old = 'bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 sm:p-5 shadow-2xs w-full flex flex-col justify-between'
card_new = 'bg-white dark:bg-[#131b26] border border-slate-100 dark:border-slate-800/40 rounded-2xl p-4 sm:p-5 shadow-sm w-full flex flex-col justify-between'
lanc_html = lanc_html.replace(card_old, card_new)

# Barra de Chips
chip_old = 'bg-slate-100/70 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800/60 rounded-2xl p-2 flex items-center gap-2 flex-wrap'
chip_new = 'bg-white/80 dark:bg-[#131b26]/70 border border-slate-100 dark:border-slate-800/40 rounded-2xl p-2 flex items-center gap-2 flex-wrap shadow-2xs'
lanc_html = lanc_html.replace(chip_old, chip_new)

# Tabela Container
tabela_old = 'bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl overflow-visible shadow-sm'
tabela_new = 'bg-white dark:bg-[#131b26] border border-slate-100 dark:border-slate-800/40 rounded-2xl overflow-visible shadow-sm'
lanc_html = lanc_html.replace(tabela_old, tabela_new)

# Thead da tabela
thead_old = 'border-b border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/40 text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider'
thead_new = 'border-b border-slate-100 dark:border-slate-800/40 bg-slate-50/50 dark:bg-slate-900/30 text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider'
lanc_html = lanc_html.replace(thead_old, thead_new)

# Tbody divide
lanc_html = lanc_html.replace(
    'divide-y divide-slate-100 dark:divide-slate-800/60 text-xs sm:text-sm',
    'divide-y divide-slate-100 dark:divide-slate-800/40 text-xs sm:text-sm'
)

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(lanc_html)
print("lancamentos.html atualizado com sucesso!")

