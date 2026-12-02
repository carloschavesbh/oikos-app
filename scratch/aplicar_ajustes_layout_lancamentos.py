with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Localizar o bloco do Navegador de Mês para adicionar o Seletor de Período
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

print('Nav check:', target_nav in text)

