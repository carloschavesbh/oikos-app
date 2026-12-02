with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Substituir o Bloco de Navegação do Mês
target_nav = '''      <!-- Navegador de Mês Centralizado: ‹ Mês AAAA › -->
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
      </div>'''

replacement_nav = '''      <!-- Navegador de Mês Centralizado: ‹ Mês AAAA › com Seletor de Período -->
      <div class="flex items-center gap-1.5 sm:gap-2 mx-auto sm:mx-0 flex-wrap sm:flex-nowrap justify-center">
        <div class="flex items-center gap-1 sm:gap-1.5">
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

        <!-- Grupo Seletor de Período: Diário | Semanal | Mensal -->
        <div class="inline-flex items-center bg-slate-100 dark:bg-slate-800 p-0.5 rounded-xl border border-slate-200/80 dark:border-slate-700/60 shadow-2xs">
          <button type="button" id="btn-periodo-diario" onclick="setEscopoPeriodo('diario')" 
                  class="px-2.5 py-1 rounded-lg text-xs font-semibold text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition cursor-pointer">
            Diário
          </button>
          <button type="button" id="btn-periodo-semanal" onclick="setEscopoPeriodo('semanal')" 
                  class="px-2.5 py-1 rounded-lg text-xs font-semibold text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition cursor-pointer">
            Semanal
          </button>
          <button type="button" id="btn-periodo-mensal" onclick="setEscopoPeriodo('mensal')" 
                  class="px-2.5 py-1 rounded-lg text-xs font-bold bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-2xs transition cursor-pointer">
            Mensal
          </button>
        </div>
      </div>'''

# 2. Localizar e Substituir os Cards de Saldo
pos_cards_start = text.find('<!-- MINI CARDS RESUMO DO MÊS E SALDO EM CAIXA (COMPACTO) -->')
pos_cards_end = text.find('    <!-- BARRA DE FILTROS EM PÍLULAS', pos_cards_start)

if pos_cards_start == -1 or pos_cards_end == -1:
    print('Erro: delimitadores de cards não encontrados!')
    exit(1)

target_cards = text[pos_cards_start:pos_cards_end]

replacement_cards = '''<!-- CARDS DE SALDO E RESUMO OPERACIONAL (DESIGN SÓBRIO & EQUILIBRADO) -->
  <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4 w-full">
    <!-- Card 1: Total Receitas -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 sm:p-5 shadow-2xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-1 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-emerald-500 shrink-0"></span> 
          <span class="truncate">Total Receitas ({{ mes_nome }})</span>
        </div>
        <div class="text-xl font-semibold text-emerald-600 dark:text-emerald-400 truncate">
          {{ total_receitas | moeda }}
        </div>
      </div>
      <div class="text-[11px] text-slate-400 dark:text-slate-500 mt-1 truncate">
        Entradas no mês
      </div>
    </div>

    <!-- Card 2: Total Despesas -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 sm:p-5 shadow-2xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-1 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full bg-rose-500 shrink-0"></span> 
          <span class="truncate">Total Despesas ({{ mes_nome }})</span>
        </div>
        <div class="text-xl font-semibold text-rose-600 dark:text-rose-400 truncate">
          {{ total_despesas | moeda }}
        </div>
      </div>
      <div class="text-[11px] text-slate-400 dark:text-slate-500 mt-1 truncate">
        Saídas e compromissos
      </div>
    </div>

    <!-- Card 3: Balanço do Período -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 sm:p-5 shadow-2xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-1 flex items-center gap-1.5">
          <span class="w-2 h-2 rounded-full {% if saldo_periodo >= 0 %}bg-emerald-500{% else %}bg-rose-500{% endif %} shrink-0"></span> 
          <span class="truncate">Balanço do Período</span>
        </div>
        <div class="text-xl font-semibold {% if saldo_periodo >= 0 %}text-emerald-600 dark:text-emerald-400{% else %}text-rose-600 dark:text-rose-400{% endif %} truncate">
          {{ saldo_periodo | moeda }}
        </div>
      </div>
      <div class="text-[11px] text-slate-400 dark:text-slate-500 mt-1 truncate">
        {% if saldo_periodo >= 0 %}Superávit{% else %}Déficit{% endif %} operacional
      </div>
    </div>

    <!-- Card 4: Saldo Atual Disponível -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 sm:p-5 shadow-2xs w-full flex flex-col justify-between">
      <div>
        <div class="text-xs font-medium text-slate-500 dark:text-slate-400 mb-1 flex items-center justify-between gap-1.5">
          <div class="flex items-center gap-1.5 min-w-0 truncate">
            <svg class="w-3.5 h-3.5 text-blue-500 dark:text-blue-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a2.25 2.25 0 00-2.25-2.25H15a3 3 0 11-6 0H5.25A2.25 2.25 0 003 12m18 0v6a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 18v-6m18 0V9M3 12V9m18 0a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 9m18 0V6a2.25 2.25 0 00-2.25-2.25H5.25A2.25 2.25 0 003 6v3"/>
            </svg>
            <span class="truncate">Saldo Atual Disponível</span>
          </div>
        </div>
        <div id="valor-saldo-atual-disponivel" class="text-xl font-semibold {% if saldo_atual_disponivel >= 0 %}text-slate-900 dark:text-white{% else %}text-rose-600 dark:text-rose-400{% endif %} truncate" title="Soma das contas ativas em caixa">
          {{ saldo_atual_disponivel | moeda }}
        </div>
      </div>
      <div class="text-[11px] text-slate-400 dark:text-slate-500 mt-1 flex items-center justify-between">
        <span class="truncate">Posição em caixa</span>
        <a href="/contas" title="Ver detalhes das contas e cofrinhos" class="inline-flex items-center gap-0.5 text-emerald-600 dark:text-emerald-400 hover:underline font-semibold ml-1 shrink-0 transition">
          <span>Contas</span>
          <svg class="w-2.5 h-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M8.25 4.5l7.5 7.5-7.5 7.5"/></svg>
        </a>
      </div>
    </div>
  </div>\n\n'''

# 3. Localizar e Atualizar o Script (variável escopoPeriodoAtual, setEscopoPeriodo e filtrarTabela)
target_js_vars = '''  let filtroOrigemAtual = 'todas';
  let filtroTipoStatusAtual = 'todos';
  let filtroCategoriaAtual = 'todas';
  let filtroResponsavelAtual = 'todos';
  let modoVisualizacaoAtual = 'fluxo'; // 'fluxo' (esconde avulsas de cartão e mostra fatura) ou 'todos' (mostra avulsas e esconde fatura)'''

replacement_js_vars = '''  let filtroOrigemAtual = 'todas';
  let filtroTipoStatusAtual = 'todos';
  let filtroCategoriaAtual = 'todas';
  let filtroResponsavelAtual = 'todos';
  let modoVisualizacaoAtual = 'fluxo'; // 'fluxo' (esconde avulsas de cartão e mostra fatura) ou 'todos' (mostra avulsas e esconde fatura)
  let escopoPeriodoAtual = 'mensal'; // 'diario', 'semanal' ou 'mensal'

  function setEscopoPeriodo(escopo) {
    escopoPeriodoAtual = escopo;
    const lista = [
      { id: 'btn-periodo-diario', key: 'diario' },
      { id: 'btn-periodo-semanal', key: 'semanal' },
      { id: 'btn-periodo-mensal', key: 'mensal' }
    ];

    lista.forEach(item => {
      const el = document.getElementById(item.id);
      if (!el) return;
      if (item.key === escopo) {
        el.className = 'px-2.5 py-1 rounded-lg text-xs font-bold bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-2xs transition cursor-pointer';
      } else {
        el.className = 'px-2.5 py-1 rounded-lg text-xs font-semibold text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white transition cursor-pointer';
      }
    });

    filtrarTabela();
  }'''

# 4. Atualizar dentro de filtrarTabela()
target_filtro_resp = '''      // 6. Filtro de Responsável
      let atendeResp = true;
      if (filtroResponsavelAtual !== 'todos') {
        atendeResp = texto.includes(filtroResponsavelAtual.toLowerCase());
      }

      // Regra de Isolamento Estrito do Mês: lançamentos de meses anteriores SÓ aparecem se o filtro for explicitamente 'atrasadas'
      let deveExibir = atendeBusca && atendeModo && atendeOrigem && atendeTipoStatus && atendeCategoria && atendeResp;
      if (ehMesPassado && filtroTipoStatusAtual !== 'atrasadas') {
        deveExibir = false;
      }'''

replacement_filtro_resp = '''      // 6. Filtro de Responsável
      let atendeResp = true;
      if (filtroResponsavelAtual !== 'todos') {
        atendeResp = texto.includes(filtroResponsavelAtual.toLowerCase());
      }

      // 7. Filtro de Escopo de Período (Diário / Semanal / Mensal)
      let atendePeriodo = true;
      if (escopoPeriodoAtual !== 'mensal') {
        const dataIso = linha.getAttribute('data-data-iso') || '';
        if (!dataIso) {
          atendePeriodo = false;
        } else {
          const anoAtual = parseInt('{{ ano }}', 10);
          const mesAtual = parseInt('{{ mes }}', 10);
          
          let refDate = new Date();
          // Se estivermos visualizando outro mês/ano, usar dia 1 daquele mês/ano como âncora
          if (refDate.getFullYear() !== anoAtual || (refDate.getMonth() + 1) !== mesAtual) {
            refDate = new Date(anoAtual, mesAtual - 1, 1);
          }

          const partes = dataIso.split('-');
          const anoL = parseInt(partes[0], 10);
          const mesL = parseInt(partes[1], 10);
          const diaL = parseInt(partes[2], 10);
          const dataLinha = new Date(anoL, mesL - 1, diaL);

          if (escopoPeriodoAtual === 'diario') {
            atendePeriodo = (dataLinha.getFullYear() === refDate.getFullYear() &&
                             dataLinha.getMonth() === refDate.getMonth() &&
                             dataLinha.getDate() === refDate.getDate());
          } else if (escopoPeriodoAtual === 'semanal') {
            const dayOfWeek = (refDate.getDay() + 6) % 7; // Segunda=0, Domingo=6
            const inicioSemana = new Date(refDate);
            inicioSemana.setDate(refDate.getDate() - dayOfWeek);
            inicioSemana.setHours(0, 0, 0, 0);

            const fimSemana = new Date(inicioSemana);
            fimSemana.setDate(inicioSemana.getDate() + 6);
            fimSemana.setHours(23, 59, 59, 999);

            atendePeriodo = (dataLinha >= inicioSemana && dataLinha <= fimSemana);
          }
        }
      }

      // Regra de Isolamento Estrito do Mês: lançamentos de meses anteriores SÓ aparecem se o filtro for explicitamente 'atrasadas'
      let deveExibir = atendeBusca && atendeModo && atendeOrigem && atendeTipoStatus && atendeCategoria && atendeResp && atendePeriodo;
      if (ehMesPassado && filtroTipoStatusAtual !== 'atrasadas') {
        deveExibir = false;
      }'''

print('Nav check:', target_nav in text)
print('Cards check:', target_cards in text)
print('JS vars check:', target_js_vars in text)
print('Filtro resp check:', target_filtro_resp in text)

if target_nav in text and target_cards in text and target_js_vars in text and target_filtro_resp in text:
    new_text = text.replace(target_nav, replacement_nav, 1)
    new_text = new_text.replace(target_cards, replacement_cards, 1)
    new_text = new_text.replace(target_js_vars, replacement_js_vars, 1)
    new_text = new_text.replace(target_filtro_resp, replacement_filtro_resp, 1)
    
    with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
        f.write(new_text)
    print('Sucesso total na aplicacao dos ajustes em lancamentos.html!')
else:
    print('Falha: algum target nao foi encontrado!')

