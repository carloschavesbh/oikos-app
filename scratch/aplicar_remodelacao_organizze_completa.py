import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Substituir a abertura de content para centralizar max-w-5xl
if '<div class="space-y-4">' in c:
    c = c.replace('<div class="space-y-4">', '<div class="max-w-5xl mx-auto px-2 sm:px-4 space-y-4 pb-12">', 1)

# 2. Substituir o cabeçalho antigo pelo novo cabeçalho compacto Organizze em 1 linha só
topo_antigo = """  <!-- CABEÇALHO & NAVEGAÇÃO DE MESES -->
  <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-200 dark:border-slate-800/80">"""

# Localizar fim do cabeçalho antigo (antes de MINI CARDS RESUMO)
p_topo = c.find('<!-- CABEÇALHO & NAVEGAÇÃO DE MESES -->')
p_cards = c.find('<!-- MINI CARDS RESUMO DO MÊS')

novo_topo = """  <!-- BARRA DE TOPO UNIFICADA & ERGONÔMICA (ORGANIZZE) -->
  <div class="bg-white dark:bg-slate-900/90 border border-slate-200 dark:border-slate-800 rounded-2xl p-2.5 sm:p-3 shadow-xs">
    <div class="flex items-center justify-between gap-2 flex-wrap sm:flex-nowrap">
      
      <!-- Botão "+ Lançamento" -->
      <button type="button" onclick="abrirModalLancamento()" 
              class="touch-target px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold text-xs sm:text-sm flex items-center gap-1.5 shadow-sm transition cursor-pointer shrink-0">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4.5v15m7.5-7.5h-15"/></svg>
        <span>Lançamento</span>
      </button>

      <!-- Navegador de Mês Centralizado: ‹ Mês AAAA › -->
      <div class="flex items-center gap-1 sm:gap-1.5 mx-auto sm:mx-0">
        <a href="/lancamentos?mes={{ mes_ant }}&ano={{ ano_ant }}{% if ordem_atual %}&ordem={{ ordem_atual }}{% endif %}" 
           title="Mês Anterior"
           class="w-8 h-8 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 flex items-center justify-center font-bold text-base transition">
          ‹
        </a>

        <div class="relative inline-flex items-center">
          <select onchange="navegarPeriodoComOrdem(this.value)" 
                  title="Saltar para outro mês"
                  class="appearance-none bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-900 dark:text-white text-xs sm:text-sm font-extrabold py-1.5 pl-3 pr-7 rounded-xl border-none shadow-xs focus:ring-2 focus:ring-emerald-500 cursor-pointer transition">
            {% for op in opcoes_periodo %}
            <option value="{{ op.valor }}" class="bg-white dark:bg-slate-900 text-slate-900 dark:text-white" {% if op.selecionado %}selected{% endif %}>
              {{ op.label }}
            </option>
            {% endfor %}
          </select>
          <span class="pointer-events-none absolute right-2.5 text-[9px] text-slate-400">▼</span>
        </div>

        <a href="/lancamentos?mes={{ mes_prox }}&ano={{ ano_prox }}{% if ordem_atual %}&ordem={{ ordem_atual }}{% endif %}" 
           title="Próximo Mês"
           class="w-8 h-8 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 flex items-center justify-center font-bold text-base transition">
          ›
        </a>
      </div>

      <!-- Ações Compactas: Ordenação ⇅, Modos de Visão 📑 e Busca 🔍 -->
      <div class="flex items-center gap-1.5 shrink-0">
        
        <!-- Botão ⇅ com Dropdown de Ordenação -->
        <div class="relative">
          <button type="button" onclick="toggleDropdownTopo('dropdown-ordem')" title="Alternar ordenação"
                  class="w-8 h-8 sm:w-9 sm:h-9 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 flex items-center justify-center transition cursor-pointer">
            <span class="text-sm font-black">⇅</span>
          </button>
          <div id="dropdown-ordem" class="hidden absolute right-0 top-full mt-1.5 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-bold text-slate-700 dark:text-slate-200">
            <button type="button" onclick="alterarOrdenacao('crescente'); fecharDropdownTopo('dropdown-ordem');" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center justify-between">
              <span>Data crescente</span>
              <span class="text-emerald-500 font-black">↑</span>
            </button>
            <button type="button" onclick="alterarOrdenacao('decrescente'); fecharDropdownTopo('dropdown-ordem');" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center justify-between border-t border-slate-100 dark:border-slate-800">
              <span>Data decrescente</span>
              <span class="text-emerald-500 font-black">↓</span>
            </button>
          </div>
        </div>

        <!-- Botão de Modos de Visualização (Fluxo de Caixa vs Todos os Lançamentos) -->
        <div class="relative">
          <button type="button" onclick="toggleDropdownTopo('dropdown-modo-visao')" id="btn-modo-visao" title="Modos de visualização"
                  class="h-8 sm:h-9 px-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 flex items-center gap-1.5 text-xs font-bold transition cursor-pointer">
            <span id="icone-modo-visao">📑</span>
            <span id="label-modo-visao" class="hidden md:inline">Fluxo de Caixa</span>
            <span class="text-[9px] text-slate-400">▼</span>
          </button>
          <div id="dropdown-modo-visao" class="hidden absolute right-0 top-full mt-1.5 w-60 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1.5 z-40 text-xs text-slate-700 dark:text-slate-200">
            <button type="button" onclick="setModoVisualizacao('fluxo'); fecharDropdownTopo('dropdown-modo-visao');" class="w-full text-left px-3.5 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 block">
              <div class="font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                <span>📑</span> Fluxo de Caixa
              </div>
              <div class="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5">Contas financeiras + Fatura consolidada</div>
            </button>
            <button type="button" onclick="setModoVisualizacao('todos'); fecharDropdownTopo('dropdown-modo-visao');" class="w-full text-left px-3.5 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 block border-t border-slate-100 dark:border-slate-800">
              <div class="font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                <span>💳</span> Todos os Lançamentos
              </div>
              <div class="text-[10px] text-slate-500 dark:text-slate-400 mt-0.5">Inclui compras no cartão e oculta fatura</div>
            </button>
          </div>
        </div>

        <!-- Botão de Busca 🔍 com Input Expansível -->
        <div class="relative flex items-center">
          <button type="button" onclick="alternarBarraBusca()" title="Buscar lançamentos"
                  class="w-8 h-8 sm:w-9 sm:h-9 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 flex items-center justify-center transition cursor-pointer">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z"/></svg>
          </button>
          <div id="container-input-busca-topo" class="hidden absolute right-0 top-0 h-9 z-30">
            <input type="text" id="filtro-busca" onkeyup="filtrarTabela()" placeholder="Buscar lançamentos..."
                   class="w-56 sm:w-72 h-9 pl-8 pr-7 bg-white dark:bg-slate-900 border border-emerald-500 rounded-xl text-xs font-semibold text-slate-900 dark:text-white shadow-xl focus:outline-none">
            <span class="absolute left-2.5 top-2.5 text-slate-400 text-xs">🔍</span>
            <button type="button" onclick="fecharBarraBusca()" class="absolute right-2 top-2 text-slate-400 hover:text-slate-600 dark:hover:text-white text-xs cursor-pointer">✕</button>
          </div>
        </div>

      </div>

    </div>
  </div>\n\n"""

if p_topo != -1 and p_cards != -1:
    c = c[:p_topo] + novo_topo + c[p_cards:]
    print("1. Cabecalho unificado inserido com sucesso!")

# 3. Substituir a barra de pesquisa/filtros antiga pela BARRA DE FILTROS EM PÍLULAS COMPACTAS (CHIPS)
p_busca_antiga = c.find('<!-- BARRA DE PESQUISA, FILTROS & ORDENAÇÃO -->')
p_tabela = c.find('<!-- TABELA / LISTA DE TRANSAÇÕES -->')

novos_chips = """  <!-- BARRA DE FILTROS EM PÍLULAS COMPACTAS (CHIPS - ORGANIZZE) -->
  <div class="bg-slate-100/70 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800/60 rounded-2xl p-2 flex items-center gap-2 overflow-x-auto custom-scroll">
    
    <!-- Chip 1: Origem / Conta / Cartão -->
    <div class="relative shrink-0">
      <button type="button" onclick="toggleDropdownTopo('chip-dropdown-origem')" id="btn-chip-origem"
              class="px-3 py-1.5 rounded-full text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 shadow-2xs hover:border-emerald-500/50">
        <span id="label-chip-origem">Origem</span>
        <span class="text-[9px] text-slate-400">⌵</span>
      </button>
      <div id="chip-dropdown-origem" class="hidden absolute left-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200 max-h-56 overflow-y-auto">
        <button type="button" onclick="aplicarFiltroOrigem('todas', 'Origem')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center justify-between">
          <span>Todas as origens</span>
        </button>
        <div class="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider border-t border-slate-100 dark:border-slate-800">Contas</div>
        {% for cb in contas_bancarias %}
        <button type="button" onclick="aplicarFiltroOrigem('{{ cb.nome }}', '{{ cb.nome }}')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center gap-2">
          <img src="/static/img/bancos/{{ cb.icone or cb.nome | icone_banco }}" onerror="this.onerror=null; this.src='/static/img/bancos/carteira.svg';" class="w-3.5 h-3.5 object-contain" alt="">
          <span class="truncate">{{ cb.nome }}</span>
        </button>
        {% endfor %}
        <div class="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider border-t border-slate-100 dark:border-slate-800">Cartões de Crédito</div>
        {% for cc in cartoes_credito %}
        <button type="button" onclick="aplicarFiltroOrigem('{{ cc.nome }}', '{{ cc.nome }}')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 flex items-center gap-2">
          <span>💳</span>
          <span class="truncate">{{ cc.nome }}</span>
        </button>
        {% endfor %}
      </div>
    </div>

    <!-- Chip 2: Tipo de Lançamento -->
    <div class="relative shrink-0">
      <button type="button" onclick="toggleDropdownTopo('chip-dropdown-tipo')" id="btn-chip-tipo"
              class="px-3 py-1.5 rounded-full text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 shadow-2xs hover:border-emerald-500/50">
        <span id="label-chip-tipo">Tipo</span>
        <span class="text-[9px] text-slate-400">⌵</span>
      </button>
      <div id="chip-dropdown-tipo" class="hidden absolute left-0 top-full mt-1.5 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200">
        <button type="button" onclick="aplicarFiltroTipoStatus('todos', 'Tipo')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Todos</button>
        <button type="button" onclick="aplicarFiltroTipoStatus('receita', 'Receitas')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 text-emerald-600 dark:text-emerald-400">📈 Receitas</button>
        <button type="button" onclick="aplicarFiltroTipoStatus('despesa', 'Despesas')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 text-rose-500">📉 Despesas</button>
        <button type="button" onclick="aplicarFiltroTipoStatus('pago', 'Pagas')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 border-t border-slate-100 dark:border-slate-800">👍 Pagas / Confirmadas</button>
        <button type="button" onclick="aplicarFiltroTipoStatus('pendente', 'Pendentes')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">⏳ Pendentes</button>
        <button type="button" onclick="aplicarFiltroTipoStatus('atrasadas', 'Atrasadas')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 text-amber-500">⚠️ Atrasadas ({% if qtd_atrasadas %}{{ qtd_atrasadas }}{% else %}0{% endif %})</button>
      </div>
    </div>

    <!-- Chip 3: Categorias -->
    <div class="relative shrink-0">
      <button type="button" onclick="toggleDropdownTopo('chip-dropdown-categoria')" id="btn-chip-categoria"
              class="px-3 py-1.5 rounded-full text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 shadow-2xs hover:border-emerald-500/50">
        <span id="label-chip-categoria">Categorias</span>
        <span class="text-[9px] text-slate-400">⌵</span>
      </button>
      <div id="chip-dropdown-categoria" class="hidden absolute left-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200 max-h-56 overflow-y-auto">
        <button type="button" onclick="aplicarFiltroCategoria('todas', 'Categorias')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Todas as categorias</button>
        <div id="lista-categorias-filtro" class="border-t border-slate-100 dark:border-slate-800">
          <button type="button" onclick="aplicarFiltroCategoria('Alimentação', 'Alimentação')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">🛒 Alimentação</button>
          <button type="button" onclick="aplicarFiltroCategoria('Habitação', 'Habitação')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">🏠 Habitação</button>
          <button type="button" onclick="aplicarFiltroCategoria('Transporte', 'Transporte')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">🚗 Transporte</button>
          <button type="button" onclick="aplicarFiltroCategoria('Saúde', 'Saúde')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">💊 Saúde</button>
          <button type="button" onclick="aplicarFiltroCategoria('Academia / Wellhub', 'Academia')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">🏋️ Academia / Wellhub</button>
          <button type="button" onclick="aplicarFiltroCategoria('Educação', 'Educação')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">📚 Educação</button>
          <button type="button" onclick="aplicarFiltroCategoria('Lazer', 'Lazer')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">🎉 Lazer</button>
          <button type="button" onclick="aplicarFiltroCategoria('Outros', 'Outros')" class="w-full text-left px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800">🏷️ Outros</button>
        </div>
      </div>
    </div>

    <!-- Chip 4: Responsável -->
    <div class="relative shrink-0">
      <button type="button" onclick="toggleDropdownTopo('chip-dropdown-responsavel')" id="btn-chip-responsavel"
              class="px-3 py-1.5 rounded-full text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 shadow-2xs hover:border-emerald-500/50">
        <span id="label-chip-responsavel">Responsável</span>
        <span class="text-[9px] text-slate-400">⌵</span>
      </button>
      <div id="chip-dropdown-responsavel" class="hidden absolute left-0 top-full mt-1.5 w-40 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-40 text-xs font-semibold text-slate-700 dark:text-slate-200">
        <button type="button" onclick="aplicarFiltroResponsavel('todos', 'Responsável')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Todos</button>
        <button type="button" onclick="aplicarFiltroResponsavel('Carlos', 'Carlos')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Carlos</button>
        <button type="button" onclick="aplicarFiltroResponsavel('Fernanda', 'Fernanda')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Fernanda</button>
        <button type="button" onclick="aplicarFiltroResponsavel('Pedro', 'Pedro')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Pedro</button>
        <button type="button" onclick="aplicarFiltroResponsavel('Família', 'Família')" class="w-full text-left px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800">Família</button>
      </div>
    </div>

    <!-- Limpar filtros se ativo -->
    <button type="button" onclick="limparTodosFiltros()" id="btn-limpar-filtros" class="hidden text-xs text-rose-500 hover:underline font-bold px-2 py-1 shrink-0 cursor-pointer">
      ✕ Limpar
    </button>
  </div>\n\n"""

if p_busca_antiga != -1 and p_tabela != -1:
    c = c[:p_busca_antiga] + novos_chips + c[p_tabela:]
    print("2. Chips de filtro inseridos com sucesso!")

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(c)

print("Template lancamentos.html atualizado parcialmente!")

