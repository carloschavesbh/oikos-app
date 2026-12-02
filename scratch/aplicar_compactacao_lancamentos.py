import sys

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Botão + Lançamento
alvo1 = '''      <!-- Botão "+ Lançamento" -->
      <button type="button" onclick="abrirModalLancamento()" 
              class="touch-target px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold text-xs sm:text-sm flex items-center gap-1.5 shadow-sm transition cursor-pointer shrink-0">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4.5v15m7.5-7.5h-15"/></svg>
        <span>Lançamento</span>
      </button>'''

subst1 = '''      <!-- Botão "+ Lançamento" -->
      <button type="button" onclick="abrirModalLancamento()" 
              class="h-9 px-3.5 text-sm font-medium rounded-lg bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white flex items-center gap-1.5 shadow-xs transition cursor-pointer shrink-0">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4.5v15m7.5-7.5h-15"/></svg>
        <span>Lançamento</span>
      </button>'''

assert alvo1 in c, 'Alvo 1 não encontrado'
c = c.replace(alvo1, subst1, 1)

# 2. Barra de Topo container z-30
alvo2 = '''    <!-- BARRA DE TOPO UNIFICADA & ERGONÔMICA (ORGANIZZE) -->
  <div class="bg-white dark:bg-slate-900/90 border border-slate-200 dark:border-slate-800 rounded-2xl p-2.5 sm:p-3 shadow-xs">'''

subst2 = '''    <!-- BARRA DE TOPO UNIFICADA & ERGONÔMICA (ORGANIZZE) -->
  <div class="relative z-30 bg-white dark:bg-slate-900/90 border border-slate-200 dark:border-slate-800 rounded-2xl p-2.5 sm:p-3 shadow-xs">'''

assert alvo2 in c, 'Alvo 2 não encontrado'
c = c.replace(alvo2, subst2, 1)

# 3. Dropdowns da barra de topo
alvo3a = 'id="dropdown-ordem" class="hidden absolute right-0 top-full mt-1.5 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-bold text-slate-700 dark:text-slate-200"'
subst3a = 'id="dropdown-ordem" class="hidden absolute right-0 top-full mt-1 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-xl py-1 z-50 text-xs font-bold text-slate-700 dark:text-slate-200"'
assert alvo3a in c, 'Alvo 3a não encontrado'
c = c.replace(alvo3a, subst3a, 1)

alvo3b = 'id="dropdown-modo-visao" class="hidden absolute right-0 top-full mt-1.5 w-60 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1.5 z-40 text-xs text-slate-700 dark:text-slate-200"'
subst3b = 'id="dropdown-modo-visao" class="hidden absolute right-0 top-full mt-1 w-60 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-xl py-1.5 z-50 text-xs text-slate-700 dark:text-slate-200"'
assert alvo3b in c, 'Alvo 3b não encontrado'
c = c.replace(alvo3b, subst3b, 1)

# 4. Compactação dos 4 cards
alvo4 = '''<!-- MINI CARDS RESUMO DO MÊS E SALDO EM CAIXA (MOBILE-FIRST) -->
  <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 sm:gap-4 w-full">
    <!-- Card 1: Total Receitas -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 shadow-sm w-full flex flex-col justify-between">
      <div>
        <div class="text-[11px] sm:text-xs text-slate-500 dark:text-slate-400 font-semibold mb-1 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-emerald-500 shrink-0"></span> 
          <span class="truncate">Total Receitas ({{ mes_nome }})</span>
        </div>
        <div class="text-xl sm:text-2xl font-black text-emerald-600 dark:text-emerald-400 truncate">
          {{ total_receitas | moeda }}
        </div>
      </div>
      <div class="text-[10px] sm:text-[11px] text-slate-400 dark:text-slate-500 mt-1 truncate">
        Entradas no mês
      </div>
    </div>

    <!-- Card 2: Total Despesas -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 shadow-sm w-full flex flex-col justify-between">
      <div>
        <div class="text-[11px] sm:text-xs text-slate-500 dark:text-slate-400 font-semibold mb-1 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-rose-500 shrink-0"></span> 
          <span class="truncate">Total Despesas ({{ mes_nome }})</span>
        </div>
        <div class="text-xl sm:text-2xl font-black text-rose-600 dark:text-rose-400 truncate">
          {{ total_despesas | moeda }}
        </div>
      </div>
      <div class="text-[10px] sm:text-[11px] text-slate-400 dark:text-slate-500 mt-1 truncate">
        Saídas e compromissos
      </div>
    </div>

    <!-- Card 3: Balanço do Período -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 shadow-sm w-full flex flex-col justify-between">
      <div>
        <div class="text-[11px] sm:text-xs text-slate-500 dark:text-slate-400 font-semibold mb-1 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full {% if saldo_periodo >= 0 %}bg-emerald-500{% else %}bg-rose-500{% endif %} shrink-0"></span> 
          <span class="truncate">Balanço do Período</span>
        </div>
        <div class="text-xl sm:text-2xl font-black {% if saldo_periodo >= 0 %}text-emerald-600 dark:text-emerald-400{% else %}text-rose-600 dark:text-rose-400{% endif %} truncate">
          {{ saldo_periodo | moeda }}
        </div>
      </div>
      <div class="text-[10px] sm:text-[11px] text-slate-400 dark:text-slate-500 mt-1 truncate">
        {% if saldo_periodo >= 0 %}Superávit operacional{% else %}Déficit operacional{% endif %}
      </div>
    </div>

    <!-- Card 4: Saldo Atual Disponível -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 shadow-sm w-full flex flex-col justify-between">
      <div>
        <div class="text-[11px] sm:text-xs text-slate-500 dark:text-slate-400 font-semibold mb-1 flex items-center justify-between gap-1.5">
          <div class="flex items-center gap-1.5 min-w-0 truncate">
            <svg class="w-3.5 h-3.5 text-blue-500 dark:text-blue-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a2.25 2.25 0 00-2.25-2.25H15a3 3 0 11-6 0H5.25A2.25 2.25 0 003 12m18 0v6a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 18v-6m18 0V9M3 12V9m18 0a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 9m18 0V6a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 6v3"/>
            </svg>
            <span class="truncate">Saldo Atual Disponível</span>
          </div>
        </div>
        <div class="text-xl sm:text-2xl font-black {% if saldo_atual_disponivel >= 0 %}text-slate-900 dark:text-white{% else %}text-rose-600 dark:text-rose-400{% endif %} truncate" title="Soma das contas ativas em caixa">
          {{ saldo_atual_disponivel | moeda }}
        </div>
      </div>
      <div class="text-[10px] sm:text-[11px] text-slate-400 dark:text-slate-500 mt-1 flex items-center justify-between">
        <span class="truncate">Posição em caixa hoje</span>
        <a href="/contas" title="Ver detalhes das contas e cofrinhos" class="inline-flex items-center gap-0.5 text-emerald-600 dark:text-emerald-400 hover:underline font-semibold ml-1 shrink-0 transition">
          <span>Contas</span>
          <svg class="w-2.5 h-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M8.25 4.5l7.5 7.5-7.5 7.5"/></svg>
        </a>
      </div>
    </div>
  </div>'''

subst4 = '''<!-- MINI CARDS RESUMO DO MÊS E SALDO EM CAIXA (COMPACTO) -->
  <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-2.5 sm:gap-3 w-full">
    <!-- Card 1: Total Receitas -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-3.5 shadow-xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-0.5 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-emerald-500 shrink-0"></span> 
          <span class="truncate">Total Receitas ({{ mes_nome }})</span>
        </div>
        <div class="text-xl md:text-2xl font-bold text-emerald-600 dark:text-emerald-400 truncate">
          {{ total_receitas | moeda }}
        </div>
      </div>
      <div class="text-[10px] text-slate-400 dark:text-slate-500 mt-0.5 truncate">
        Entradas no mês
      </div>
    </div>

    <!-- Card 2: Total Despesas -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-3.5 shadow-xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-0.5 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-rose-500 shrink-0"></span> 
          <span class="truncate">Total Despesas ({{ mes_nome }})</span>
        </div>
        <div class="text-xl md:text-2xl font-bold text-rose-600 dark:text-rose-400 truncate">
          {{ total_despesas | moeda }}
        </div>
      </div>
      <div class="text-[10px] text-slate-400 dark:text-slate-500 mt-0.5 truncate">
        Saídas e compromissos
      </div>
    </div>

    <!-- Card 3: Balanço do Período -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-3.5 shadow-xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-0.5 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full {% if saldo_periodo >= 0 %}bg-emerald-500{% else %}bg-rose-500{% endif %} shrink-0"></span> 
          <span class="truncate">Balanço do Período</span>
        </div>
        <div class="text-xl md:text-2xl font-bold {% if saldo_periodo >= 0 %}text-emerald-600 dark:text-emerald-400{% else %}text-rose-600 dark:text-rose-400{% endif %} truncate">
          {{ saldo_periodo | moeda }}
        </div>
      </div>
      <div class="text-[10px] text-slate-400 dark:text-slate-500 mt-0.5 truncate">
        {% if saldo_periodo >= 0 %}Superávit{% else %}Déficit{% endif %} operacional
      </div>
    </div>

    <!-- Card 4: Saldo Atual Disponível -->
    <div class="bg-white dark:bg-slate-900/80 border border-slate-200 dark:border-slate-800 rounded-2xl p-3.5 shadow-xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-0.5 flex items-center justify-between gap-1.5">
          <div class="flex items-center gap-1.5 min-w-0 truncate">
            <svg class="w-3.5 h-3.5 text-blue-500 dark:text-blue-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a2.25 2.25 0 00-2.25-2.25H15a3 3 0 11-6 0H5.25A2.25 2.25 0 003 12m18 0v6a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 18v-6m18 0V9M3 12V9m18 0a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 9m18 0V6a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 6v3"/>
            </svg>
            <span class="truncate">Saldo Atual Disponível</span>
          </div>
        </div>
        <div class="text-xl md:text-2xl font-bold {% if saldo_atual_disponivel >= 0 %}text-slate-900 dark:text-white{% else %}text-rose-600 dark:text-rose-400{% endif %} truncate" title="Soma das contas ativas em caixa">
          {{ saldo_atual_disponivel | moeda }}
        </div>
      </div>
      <div class="text-[10px] text-slate-400 dark:text-slate-500 mt-0.5 flex items-center justify-between">
        <span class="truncate">Posição em caixa</span>
        <a href="/contas" title="Ver detalhes das contas e cofrinhos" class="inline-flex items-center gap-0.5 text-emerald-600 dark:text-emerald-400 hover:underline font-semibold ml-1 shrink-0 transition">
          <span>Contas</span>
          <svg class="w-2.5 h-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M8.25 4.5l7.5 7.5-7.5 7.5"/></svg>
        </a>
      </div>
    </div>
  </div>'''

assert alvo4 in c, 'Alvo 4 não encontrado'
c = c.replace(alvo4, subst4, 1)

# 5. Barra de Filtros e Dropdowns
alvo5 = '''    <!-- BARRA DE FILTROS EM PÍLULAS COMPACTAS (CHIPS - ORGANIZZE) -->
  <div class="bg-slate-100/70 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800/60 rounded-2xl p-2 flex items-center gap-2 overflow-x-auto custom-scroll">'''

subst5 = '''    <!-- BARRA DE FILTROS EM PÍLULAS COMPACTAS (CHIPS - ORGANIZZE) -->
  <div class="relative z-30 bg-slate-100/70 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800/60 rounded-2xl p-2 flex items-center gap-2 flex-wrap">'''

assert alvo5 in c, 'Alvo 5 não encontrado'
c = c.replace(alvo5, subst5, 1)

# Dropdowns dos chips
alvo_chip1 = 'id="chip-dropdown-origem" class="hidden absolute left-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200 max-h-56 overflow-y-auto"'
subst_chip1 = 'id="chip-dropdown-origem" class="hidden absolute left-0 top-full mt-1 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200 max-h-56 overflow-y-auto"'
assert alvo_chip1 in c, 'Alvo chip 1 não encontrado'
c = c.replace(alvo_chip1, subst_chip1, 1)

alvo_chip2 = 'id="chip-dropdown-tipo" class="hidden absolute left-0 top-full mt-1.5 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200"'
subst_chip2 = 'id="chip-dropdown-tipo" class="hidden absolute left-0 top-full mt-1 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200"'
assert alvo_chip2 in c, 'Alvo chip 2 não encontrado'
c = c.replace(alvo_chip2, subst_chip2, 1)

alvo_chip3 = 'id="chip-dropdown-categoria" class="hidden absolute left-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200 max-h-56 overflow-y-auto"'
subst_chip3 = 'id="chip-dropdown-categoria" class="hidden absolute left-0 top-full mt-1 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200 max-h-56 overflow-y-auto"'
assert alvo_chip3 in c, 'Alvo chip 3 não encontrado'
c = c.replace(alvo_chip3, subst_chip3, 1)

alvo_chip4 = 'id="chip-dropdown-responsavel" class="hidden absolute left-0 top-full mt-1.5 w-40 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200"'
subst_chip4 = 'id="chip-dropdown-responsavel" class="hidden absolute left-0 top-full mt-1 w-40 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200"'
assert alvo_chip4 in c, 'Alvo chip 4 não encontrado'
c = c.replace(alvo_chip4, subst_chip4, 1)

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(c)

print('SUCCESS: templates/lancamentos.html atualizado!')
