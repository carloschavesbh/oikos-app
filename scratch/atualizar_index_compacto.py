# Script para construir o templates/index.html otimizado e compacto

novo_index_html = '''{% extends "base.html" %}

{% block title %}Visão Geral • Oikos{% endblock %}

{% block content %}
<div class="space-y-4">

  <!-- ===================================================================== -->
  <!-- [ TOPO COMPACTO: TÍTULO, DATA E AÇÕES RÁPIDAS ]                      -->
  <!-- ===================================================================== -->
  <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-2 border-b border-slate-200/60 dark:border-slate-800/60">
    <div class="flex items-center gap-2.5 flex-wrap">
      <h1 class="text-xl sm:text-2xl font-black text-slate-900 dark:text-white tracking-tight flex items-center gap-2">
        <span>Visão Geral</span>
      </h1>
      <span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700/60 shadow-xs">
        {{ d.hoje_formatado }} • {{ d.dia_semana }}
      </span>
      {% if d.tot_atrasadas > 0 %}
      <span class="px-2 py-0.5 rounded-full text-[11px] font-extrabold bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/20">
        {{ d.atrasadas | length }} conta(s) atrasada(s)
      </span>
      {% endif %}
    </div>

    <!-- Ações Compactas do Topo -->
    <div class="flex items-center gap-2">
      <button type="button" onclick="abrirModalTransacaoGlobal('despesa')"
              class="touch-target px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-extrabold text-xs shadow-sm shadow-emerald-600/30 transition flex items-center gap-1.5 cursor-pointer">
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 4v16m8-8H4"></path>
        </svg>
        <span>Nova Transação</span>
      </button>
      <a href="/lancamentos"
         class="touch-target px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-bold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition">
        Lançamentos →
      </a>
    </div>
  </div>

  <!-- ===================================================================== -->
  <!-- [ GRADE DE 3 COLUNAS HORIZONTAL E COMPACTA PARA PC ]                  -->
  <!-- ===================================================================== -->
  <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 1: SALDO EM CAIXA COM SPARKLINE/CURVA DE EVOLUÇÃO           -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-1.5">
          <div class="flex items-center gap-1.5">
            <span class="text-base">🏦</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Saldo Consolidado</span>
            <button type="button" onclick="abrirModalInfoSaldo()" aria-label="Informações sobre o saldo"
                    class="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-xs cursor-pointer p-0.5 rounded transition">
              ⓘ
            </button>
          </div>
          <a href="/contas" class="text-[11px] font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Ver Contas →
          </a>
        </div>

        <div class="flex items-baseline justify-between gap-2">
          <div class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
            R$ {{ d.saldo_caixa | moeda }}
          </div>
          <span class="text-[11px] font-medium text-slate-500 dark:text-slate-400">
            Base: {{ d.hoje_formatado }}
          </span>
        </div>
      </div>

      <!-- Sparkline / Gráfico de Evolução (Histórico 7d Realizado + Projeção 7d Determinística) -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80">
        <div class="flex items-center justify-between text-[10px] text-slate-400 font-semibold mb-1">
          <span>Evolução do Saldo (15 dias)</span>
          <span class="flex items-center gap-2">
            <span class="flex items-center gap-1">
              <span class="w-2.5 h-0.5 bg-emerald-500 inline-block rounded"></span> Realizado
            </span>
            <span class="flex items-center gap-1">
              <span class="w-2.5 h-0.5 border-b border-dashed border-sky-400 inline-block"></span> Projeção
            </span>
          </span>
        </div>

        <!-- SVG Sparkline Limpo e Rápido -->
        <div class="w-full h-16 relative">
          {% set pts = d.curva_saldo.pontos %}
          {% set min_val = d.curva_saldo.min_saldo %}
          {% set max_val = d.curva_saldo.max_saldo %}
          {% set range_val = (max_val - min_val) if (max_val > min_val) else 1.0 %}
          
          <svg class="w-full h-full overflow-visible" viewBox="0 0 280 60" preserveAspectRatio="none">
            <!-- Linha zero de referência se cruzar zero -->
            {% if min_val < 0 and max_val > 0 %}
            {% set y_zero = 60 - ((0 - min_val) / range_val * 50 + 5) %}
            <line x1="0" y1="{{ y_zero }}" x2="280" y2="{{ y_zero }}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="2 2" class="dark:stroke-slate-800" />
            {% endif %}

            <!-- Trecho Realizado (Pontos 0 a 7) -->
            {% set path_real = [] %}
            {% for i in range(8) %}
              {% set pt = pts[i] %}
              {% set x = (i / 14) * 280 %}
              {% set y = 60 - ((pt.saldo - min_val) / range_val * 46 + 7) %}
              {% if loop.first %}
                {% set _ = path_real.append("M " ~ x ~ " " ~ y) %}
              {% else %}
                {% set _ = path_real.append("L " ~ x ~ " " ~ y) %}
              {% endif %}
            {% endfor %}
            <path d="{{ path_real | join(' ') }}" fill="none" stroke="#10b981" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />

            <!-- Trecho Projetado (Pontos 7 a 14) -->
            {% set path_proj = [] %}
            {% for i in range(7, 15) %}
              {% set pt = pts[i] %}
              {% set x = (i / 14) * 280 %}
              {% set y = 60 - ((pt.saldo - min_val) / range_val * 46 + 7) %}
              {% if loop.first %}
                {% set _ = path_proj.append("M " ~ x ~ " " ~ y) %}
              {% else %}
                {% set _ = path_proj.append("L " ~ x ~ " " ~ y) %}
              {% endif %}
            {% endfor %}
            <path d="{{ path_proj | join(' ') }}" fill="none" stroke="#0284c7" stroke-width="2" stroke-dasharray="3 3" stroke-linecap="round" stroke-linejoin="round" />

            <!-- Ponto de Hoje -->
            {% set x_hoje = (7 / 14) * 280 %}
            {% set y_hoje = 60 - ((d.curva_saldo.saldo_hoje - min_val) / range_val * 46 + 7) %}
            <circle cx="{{ x_hoje }}" cy="{{ y_hoje }}" r="4" fill="#10b981" stroke="#ffffff" stroke-width="1.5" class="dark:stroke-slate-900" />
          </svg>
        </div>

        <div class="flex items-center justify-between text-[9px] text-slate-400 mt-1 font-mono">
          <span>{{ pts[0].data }}</span>
          <span class="font-bold text-emerald-600 dark:text-emerald-400">Hoje ({{ pts[7].data }})</span>
          <span>{{ pts[14].data }}</span>
        </div>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 2: ENTRADAS DO MÊS COM COMPOSIÇÃO SOB DEMANDA                -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-1.5">
          <div class="flex items-center gap-1.5">
            <span class="text-base">🟢</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Entradas do Mês</span>
            <button type="button" onclick="abrirModalComposicaoEntradas()" aria-label="Ver composição de entradas"
                    class="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-xs cursor-pointer p-0.5 rounded transition">
              ⓘ
            </button>
          </div>
          <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400">
            {{ d.mes_nome }}/{{ d.ano }}
          </span>
        </div>

        <div class="flex items-baseline justify-between gap-2">
          <div class="text-2xl font-black text-emerald-600 dark:text-emerald-400 tracking-tight">
            R$ {{ d.detalhes_entradas.total_recebido | moeda }}
          </div>
          <span class="text-[11px] font-medium text-slate-500 dark:text-slate-400">
            Recebido
          </span>
        </div>
      </div>

      <!-- Linhas menores com discriminação qualitativa real -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80 space-y-1.5">
        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Renda do Trabalho:
          </span>
          <span class="font-bold text-slate-900 dark:text-white">
            R$ {{ d.detalhes_entradas.trabalho_total | moeda }}
          </span>
        </div>

        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Outras / Empréstimos:
          </span>
          <span class="font-bold text-slate-900 dark:text-white">
            R$ {{ d.detalhes_entradas.emprestimos_total | moeda }}
          </span>
        </div>

        {% if d.receita_prevista > 0 %}
        <div class="flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400 pt-1 border-t border-dashed border-slate-100 dark:border-slate-800">
          <span>Previsto a receber no mês:</span>
          <span class="font-bold text-sky-600 dark:text-sky-400">R$ {{ d.receita_prevista | moeda }}</span>
        </div>
        {% endif %}

        <div class="pt-1 flex items-center justify-between">
          <button type="button" onclick="abrirModalComposicaoEntradas()"
                  class="text-[11px] font-bold text-emerald-600 dark:text-emerald-400 hover:underline cursor-pointer flex items-center gap-1">
            <span>ⓘ Ver Composição e Produção 99</span>
          </button>
          <a href="/planejamento" class="text-[11px] text-slate-400 hover:text-slate-600 dark:hover:text-slate-300">
            Planejamento →
          </a>
        </div>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 3: DESPESAS DO MÊS (BAIXO E COMPACTO)                       -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-1.5">
          <div class="flex items-center gap-1.5">
            <span class="text-base">🔴</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Despesas do Mês</span>
            <button type="button" onclick="abrirModalInfoDespesas()" aria-label="Informações sobre despesas"
                    class="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-xs cursor-pointer p-0.5 rounded transition">
              ⓘ
            </button>
          </div>
          <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400">
            {{ d.mes_nome }}/{{ d.ano }}
          </span>
        </div>

        <div class="flex items-baseline justify-between gap-2">
          <div class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
            R$ {{ d.despesa_mensal | moeda }}
          </div>
          <span class="text-[11px] font-medium text-slate-500 dark:text-slate-400">
            Pagas + Pendentes
          </span>
        </div>
      </div>

      <!-- Linhas menores: Pagas e A Pagar com barra de cobertura -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80 space-y-1.5">
        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Pagas no mês:
          </span>
          <span class="font-bold text-emerald-600 dark:text-emerald-400">
            R$ {{ d.despesas_pagas | moeda }}
          </span>
        </div>

        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-rose-500"></span> A pagar / pendentes:
          </span>
          <span class="font-bold text-rose-600 dark:text-rose-400">
            R$ {{ d.despesas_pendentes | moeda }}
          </span>
        </div>

        <!-- Barra de Progresso de Execução -->
        <div class="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden mt-1">
          {% set pct_pago = ((d.despesas_pagas / d.despesa_mensal) * 100) if d.despesa_mensal > 0 else 0 %}
          <div class="bg-emerald-500 h-1.5 rounded-full transition-all duration-300" style="width: {{ pct_pago | round(1) }}%"></div>
        </div>

        <div class="pt-1 flex items-center justify-between text-[11px]">
          <span class="text-slate-400 font-semibold">{{ pct_pago | round(1) }}% liquidado</span>
          <a href="/lancamentos" class="font-bold text-rose-600 dark:text-rose-400 hover:underline">
            Ver Lançamentos →
          </a>
        </div>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 4: MEU PATRIMÔNIO (SÍNTESE COMPACTA)                         -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-1.5">
          <div class="flex items-center gap-1.5">
            <span class="text-base">💎</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Patrimônio Líquido</span>
          </div>
          <a href="/patrimonio" class="text-[11px] font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Meu Patrimônio →
          </a>
        </div>

        <div class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
          R$ {{ d.resumo_patrimonio.patrimonio_liquido | moeda if d.resumo_patrimonio else '0,00' }}
        </div>
      </div>

      <!-- Ativos e Passivos sem listar bens ou parcelas avulsas -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80 space-y-1.5">
        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300">Ativos Totais:</span>
          <span class="font-bold text-emerald-600 dark:text-emerald-400">
            R$ {{ d.resumo_patrimonio.ativos.total | moeda if d.resumo_patrimonio else '0,00' }}
          </span>
        </div>

        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300">Passivos Consolidados:</span>
          <span class="font-bold text-rose-600 dark:text-rose-400">
            R$ {{ d.resumo_patrimonio.passivos.total | moeda if d.resumo_patrimonio else '0,00' }}
          </span>
        </div>

        <div class="pt-1">
          <p class="text-[10px] text-slate-400 leading-snug">
            ✓ Exclui contas cotidianas do orçamento conforme regra aprovada.
          </p>
        </div>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 5: GASTOS POR CATEGORIA (ROSCA SVG INTERATIVA)               -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-2">
          <div class="flex items-center gap-1.5">
            <span class="text-base">🏷️</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Gastos por Categoria</span>
          </div>

          <!-- Seletor Pagas / Cadastradas -->
          <div class="flex items-center bg-slate-100 dark:bg-slate-800 p-0.5 rounded-lg text-[10px] font-bold">
            <button type="button" onclick="alternarRoscaCategorias('pagas')" id="btn-rosca-pagas"
                    class="px-2 py-0.5 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs cursor-pointer">
              Pagas
            </button>
            <button type="button" onclick="alternarRoscaCategorias('todas')" id="btn-rosca-todas"
                    class="px-2 py-0.5 rounded-md text-slate-500 dark:text-slate-400 hover:text-slate-800 cursor-pointer">
              Todas
            </button>
          </div>
        </div>
      </div>

      <!-- Container das Roscas (Pagas vs Todas) -->
      <div class="mt-1">
        <!-- 1. Visão Pagas -->
        <div id="visao-rosca-pagas" class="space-y-2">
          {% if d.gastos_categoria.pagas.tem_dados %}
          <div class="flex items-center gap-3">
            <!-- Rosca SVG Simples -->
            <div class="w-20 h-20 shrink-0 relative flex items-center justify-center">
              <svg class="w-full h-full -rotate-90" viewBox="0 0 36 36">
                <circle cx="18" cy="18" r="14" fill="none" class="stroke-slate-100 dark:stroke-slate-800" stroke-width="4"></circle>
                {% set acum = 0.0 %}
                {% for c in d.gastos_categoria.pagas.categorias %}
                  {% set dash = (c.pct * 0.88) | round(2) %}
                  <circle cx="18" cy="18" r="14" fill="none" stroke="{{ c.cor }}" stroke-width="4"
                          stroke-dasharray="{{ dash }} 88" stroke-dashoffset="{{ -acum }}" stroke-linecap="round"></circle>
                  {% set acum = acum + dash %}
                {% endfor %}
              </svg>
              <span class="absolute text-[9px] font-extrabold text-slate-700 dark:text-slate-300">Pagas</span>
            </div>

            <!-- Legenda Compacta -->
            <div class="flex-grow space-y-1 overflow-hidden">
              {% for c in d.gastos_categoria.pagas.categorias[:3] %}
              <div class="flex items-center justify-between text-xs gap-1">
                <div class="flex items-center gap-1.5 truncate">
                  <span class="w-2 h-2 rounded-full shrink-0" style="background-color: {{ c.cor }};"></span>
                  <span class="truncate text-slate-700 dark:text-slate-300">{{ c.categoria }}</span>
                </div>
                <span class="font-bold shrink-0 text-slate-900 dark:text-white">R$ {{ c.valor | moeda }}</span>
              </div>
              {% endfor %}
            </div>
          </div>
          {% else %}
          <p class="text-xs text-slate-400 py-4 text-center">Nenhum gasto pago no mês.</p>
          {% endif %}
        </div>

        <!-- 2. Visão Todas Cadastradas (Hidden por padrão) -->
        <div id="visao-rosca-todas" class="hidden space-y-2">
          {% if d.gastos_categoria.todas.tem_dados %}
          <div class="flex items-center gap-3">
            <div class="w-20 h-20 shrink-0 relative flex items-center justify-center">
              <svg class="w-full h-full -rotate-90" viewBox="0 0 36 36">
                <circle cx="18" cy="18" r="14" fill="none" class="stroke-slate-100 dark:stroke-slate-800" stroke-width="4"></circle>
                {% set acum_t = 0.0 %}
                {% for c in d.gastos_categoria.todas.categorias %}
                  {% set dash = (c.pct * 0.88) | round(2) %}
                  <circle cx="18" cy="18" r="14" fill="none" stroke="{{ c.cor }}" stroke-width="4"
                          stroke-dasharray="{{ dash }} 88" stroke-dashoffset="{{ -acum_t }}"></circle>
                  {% set acum_t = acum_t + dash %}
                {% endfor %}
              </svg>
              <span class="absolute text-[9px] font-extrabold text-slate-700 dark:text-slate-300">Todas</span>
            </div>

            <div class="flex-grow space-y-1 overflow-hidden">
              {% for c in d.gastos_categoria.todas.categorias[:3] %}
              <div class="flex items-center justify-between text-xs gap-1">
                <div class="flex items-center gap-1.5 truncate">
                  <span class="w-2 h-2 rounded-full shrink-0" style="background-color: {{ c.cor }};"></span>
                  <span class="truncate text-slate-700 dark:text-slate-300">{{ c.categoria }}</span>
                </div>
                <span class="font-bold shrink-0 text-slate-900 dark:text-white">R$ {{ c.valor | moeda }}</span>
              </div>
              {% endfor %}
            </div>
          </div>
          {% else %}
          <p class="text-xs text-slate-400 py-4 text-center">Nenhuma despesa cadastrada no mês.</p>
          {% endif %}
        </div>

        <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
          <span class="text-slate-400">Total: R$ <span id="label-total-rosca">{{ d.gastos_categoria.pagas.total | moeda }}</span></span>
          <a href="/planejamento" class="text-sky-600 dark:text-sky-400 font-bold hover:underline">
            Ver Categorias →
          </a>
        </div>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 6: CONTAS, CARTÕES & PAGA LEVE (LINHAS COMPACTAS)            -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-2">
          <div class="flex items-center gap-1.5">
            <span class="text-base">💳</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Contas & Paga Leve</span>
          </div>
          <a href="/contas" class="text-[11px] font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Gerenciar →
          </a>
        </div>

        <!-- Linhas Compactas -->
        <div class="space-y-2 mt-1">
          <!-- Contas Bancárias -->
          {% for c in d.contas %}
          <div class="flex items-center justify-between text-xs">
            <div class="flex items-center gap-2 truncate">
              <span>{{ c.icone }}</span>
              <span class="truncate font-semibold text-slate-800 dark:text-slate-200">{{ c.nome }}</span>
            </div>
            <span class="font-extrabold text-slate-900 dark:text-white">R$ {{ c.saldo_atual | moeda }}</span>
          </div>
          {% endfor %}

          <!-- Cartão de Crédito -->
          {% if d.cartao %}
          <div class="pt-1 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-xs">
            <div class="flex items-center gap-2 truncate">
              <span>💳</span>
              <span class="truncate font-semibold text-slate-800 dark:text-slate-200">{{ d.cartao.nome }}</span>
            </div>
            <div class="text-right">
              <span class="font-extrabold text-rose-600 dark:text-rose-400">R$ {{ (d.cartao.limite_total - d.cartao.limite_disponivel) | moeda }}</span>
              <span class="text-[10px] text-slate-400 block font-normal">Disp: R$ {{ d.cartao.limite_disponivel | moeda }}</span>
            </div>
          </div>
          {% endif %}

          <!-- Paga Leve -->
          <div class="pt-1 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-xs">
            <div class="flex items-center gap-2 truncate">
              <span>⚡</span>
              <span class="truncate font-semibold text-purple-600 dark:text-purple-400">Paga Leve</span>
            </div>
            <div class="text-right">
              <span class="font-extrabold text-purple-600 dark:text-purple-400">R$ {{ d.pagaleve_resumo.mes_valor | moeda }}</span>
              <span class="text-[10px] text-slate-400 block font-normal">{{ d.pagaleve_resumo.mes_qtd }} parc. no mês</span>
            </div>
          </div>
        </div>
      </div>

      <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
        <a href="/cartoes" class="text-slate-500 hover:text-slate-800 dark:hover:text-slate-200">
          Cartões →
        </a>
        <a href="/pagaleve" class="font-bold text-purple-600 dark:text-purple-400 hover:underline">
          Acessar Paga Leve →
        </a>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 7: CONTAS IMEDIATAS (HOJE + ATRASADAS COM AÇÕES COMPACTAS)   -->
    <!-- ----------------------------------------------------------------- -->
    <div class="col-span-1 md:col-span-2 lg:col-span-2 bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs">
      <div class="flex items-center justify-between gap-2 mb-3 pb-2 border-b border-slate-100 dark:border-slate-800/80">
        <div class="flex items-center gap-2">
          <span class="text-base">⏰</span>
          <h3 class="font-extrabold text-sm text-slate-900 dark:text-white">Contas Imediatas</h3>
          <span class="text-xs text-slate-400">({{ d.vence_hoje | length + d.atrasadas | length }} pendentes)</span>
        </div>
        <div class="flex items-center gap-2">
          {% if d.tot_atrasadas > 0 %}
          <span class="text-xs font-bold text-rose-600 dark:text-rose-400">
            Atrasadas: R$ {{ d.tot_atrasadas | moeda }}
          </span>
          {% endif %}
          <a href="/lancamentos" class="text-xs font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Todas →
          </a>
        </div>
      </div>

      <!-- Lista de Contas Imediatas -->
      <div class="space-y-2">
        {% set todas_imediatas = d.atrasadas + d.vence_hoje %}
        {% if todas_imediatas %}
          {% for item in todas_imediatas[:6] %}
          <div id="linha-conta-index-{{ item.id }}" class="flex items-center justify-between gap-2 p-2 rounded-xl bg-slate-50 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800 transition">
            
            <!-- Descrição e Vencimento -->
            <div class="flex items-center gap-2.5 truncate">
              {% if item.dias_atraso is defined and item.dias_atraso > 0 %}
              <span class="px-1.5 py-0.5 rounded text-[10px] font-extrabold bg-rose-500/20 text-rose-600 dark:text-rose-400 shrink-0">
                {{ item.dias_atraso }}d atraso
              </span>
              {% else %}
              <span class="px-1.5 py-0.5 rounded text-[10px] font-extrabold bg-amber-500/20 text-amber-600 dark:text-amber-400 shrink-0">
                Vence Hoje
              </span>
              {% endif %}
              <div class="truncate">
                <span class="font-bold text-xs text-slate-800 dark:text-slate-200 block truncate">{{ item.descricao }}</span>
                <span class="text-[10px] text-slate-400">{{ item.categoria }} • Venc. {{ item.data }}</span>
              </div>
            </div>

            <!-- Valor e Ações Compactas -->
            <div class="flex items-center gap-2 shrink-0">
              <span class="font-extrabold text-xs text-slate-900 dark:text-white">R$ {{ item.valor | moeda }}</span>

              <!-- Botão Compacto: Baixar / Pagar -->
              <button type="button"
                      onclick="abrirModalBaixa('{{ item.id }}', '{{ item.descricao }}', '{{ item.valor }}', '{{ item.conta }}', '{{ item.conta_id }}')"
                      aria-label="Registrar pagamento de {{ item.descricao }} ({{ item.valor | moeda }})"
                      title="Registrar pagamento"
                      class="touch-target p-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white transition shadow-xs flex items-center justify-center cursor-pointer">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"></path>
                </svg>
              </button>

              <!-- Menu Compacto '⋯' -->
              <div class="relative dropdown-container">
                <button type="button"
                        onclick="toggleDropdownAcoesIndex(event, '{{ item.id }}')"
                        aria-label="Mais opções para {{ item.descricao }}"
                        class="touch-target p-1.5 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-500 transition cursor-pointer">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M12 6.75a1.5 1.5 0 110-3 1.5 1.5 0 010 3zm0 5.25a1.5 1.5 0 110-3 1.5 1.5 0 010 3zm0 5.25a1.5 1.5 0 110-3 1.5 1.5 0 010 3z"></path>
                  </svg>
                </button>
                <div id="dropdown-index-{{ item.id }}" class="hidden absolute right-0 top-8 z-30 w-44 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl shadow-xl p-1 text-xs">
                  <a href="/lancamentos?id={{ item.id }}" class="flex items-center gap-2 px-2.5 py-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300">
                    <span>✏️</span> Ver em Lançamentos
                  </a>
                  <button type="button" onclick="confirmarExclusaoIndex('{{ item.id }}', '{{ item.descricao }}', '{{ item.valor }}', '{{ item.data }}')"
                          class="w-full flex items-center gap-2 px-2.5 py-1.5 rounded-lg hover:bg-rose-50 dark:hover:bg-rose-950/40 text-rose-600 dark:text-rose-400 text-left">
                    <span>🗑️</span> Excluir / Cancelar
                  </button>
                </div>
              </div>
            </div>

          </div>
          {% endfor %}
        {% else %}
          <div class="py-6 text-center text-slate-400">
            <span class="text-2xl block mb-1">🎉</span>
            <span class="text-xs font-semibold">Tudo em dia! Nenhuma conta pendente para hoje ou em atraso.</span>
          </div>
        {% endif %}
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 8: FOCO DO DIA & METAS (OIKOS DRIVE + MISSÃO)                -->
    <!-- ----------------------------------------------------------------- -->
    <div class="col-span-1 bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-2 pb-2 border-b border-slate-100 dark:border-slate-800/80">
          <div class="flex items-center gap-1.5">
            <span class="text-base">🎯</span>
            <h3 class="font-extrabold text-sm text-slate-900 dark:text-white">Foco do Dia</h3>
          </div>
          <a href="/motorista" class="text-[11px] font-bold text-amber-600 dark:text-amber-400 hover:underline">
            Oikos Drive →
          </a>
        </div>

        <!-- Meta 99 Hoje (Ref: R$ 35/h) -->
        <div class="space-y-2">
          <div class="flex items-baseline justify-between text-xs">
            <span class="text-slate-600 dark:text-slate-300">Meta Bruta Hoje:</span>
            <span class="font-extrabold text-slate-900 dark:text-white">R$ {{ d.meta_bruta_hoje | moeda }} ({{ d.horas_hoje_meta }}h)</span>
          </div>

          <div class="flex items-baseline justify-between text-xs">
            <span class="text-slate-600 dark:text-slate-300">Produzido Hoje:</span>
            <span class="font-extrabold text-amber-600 dark:text-amber-400">R$ {{ d.bruto_hoje | moeda }} ({{ d.horas_hoje_real }}h)</span>
          </div>

          <div class="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div class="bg-amber-500 h-1.5 rounded-full" style="width: {{ [d.pct_meta_hoje, 100] | min }}%"></div>
          </div>

          <div class="flex items-center justify-between text-[11px] text-slate-400">
            <span>{{ d.pct_meta_hoje }}% da meta</span>
            <span>Falta: R$ {{ d.restante_meta_hoje | moeda }}</span>
          </div>
        </div>

        <!-- Missão Ativa da Semana -->
        {% if d.missao and d.missao.tem_missao %}
        <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80">
          <div class="flex items-center justify-between text-xs font-bold text-slate-800 dark:text-slate-200 mb-1">
            <span class="flex items-center gap-1">
              <span>🎯</span> {{ d.missao.nome }}
            </span>
            <span class="text-emerald-600 dark:text-emerald-400">R$ {{ d.missao.valor_acumulado | moeda }}</span>
          </div>
          <div class="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div class="bg-emerald-500 h-1.5 rounded-full" style="width: {{ d.missao.percentual | default(0) }}%"></div>
          </div>
        </div>
        {% endif %}
      </div>

      <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
        <a href="/missoes" class="font-bold text-sky-600 dark:text-sky-400 hover:underline">
          Missões & Metas →
        </a>
        <a href="/objetivos" class="font-bold text-emerald-600 dark:text-emerald-400 hover:underline">
          Cofrinhos →
        </a>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 9: CALENDÁRIO ANUAL & RESERVAS (RECOLHÍVEL, COMPACTO)        -->
    <!-- ----------------------------------------------------------------- -->
    {% if d.resumo_despesas_anuais %}
    <div class="col-span-1 md:col-span-2 lg:col-span-3 bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs">
      <div class="flex items-center justify-between cursor-pointer select-none" onclick="alternarSecaoAnual()">
        <div class="flex items-center gap-2">
          <span class="text-base">📅</span>
          <div>
            <h4 class="font-extrabold text-xs sm:text-sm text-slate-900 dark:text-white">Despesas Anuais & Cobertura de Reservas</h4>
            <p class="text-[11px] text-slate-400">Taxa Global: {{ d.resumo_despesas_anuais.taxa_cobertura }}% • Previsto no Ano: R$ {{ d.resumo_despesas_anuais.total_previsto | moeda }}</p>
          </div>
        </div>
        <div class="flex items-center gap-2">
          <span id="icone-chevron-anual" class="text-slate-400 text-xs transition-transform duration-200">▾</span>
        </div>
      </div>

      <div id="corpo-secao-anual" class="hidden mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80">
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
          {% for despesa in d.resumo_despesas_anuais.proximas %}
          <div class="p-2.5 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50 dark:bg-slate-800/40 text-xs">
            <div class="flex items-center justify-between font-bold text-slate-800 dark:text-slate-200 mb-1">
              <span class="truncate">{{ despesa.nome }}</span>
              <span>R$ {{ despesa.valor_previsto | moeda }}</span>
            </div>
            <div class="flex items-center justify-between text-[11px] text-slate-400">
              <span>Mês {{ despesa.mes_alvo }}</span>
              <span class="text-emerald-600 dark:text-emerald-400 font-semibold">{{ despesa.taxa_cobertura }}% reservado</span>
            </div>
          </div>
          {% endfor %}
        </div>
      </div>
    </div>
    {% endif %}

  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 1: BAIXA DE CONTA (MANTIDO E PRESERVADO) ]                    -->
<!-- ===================================================================== -->
<div id="modal-baixa" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-sm p-5 shadow-2xl space-y-4">
    <div class="text-center">
      <span class="text-3xl">💸</span>
      <h3 class="font-extrabold text-base text-slate-900 dark:text-white mt-1">Registrar Pagamento</h3>
      <p id="modal-desc" class="text-xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">Deseja liquidar esta obrigação?</p>
      <p id="modal-valor" class="text-2xl font-black text-emerald-600 dark:text-emerald-400 mt-1">R$ 0,00</p>
    </div>

    <div>
      <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Conta Debitada*</label>
      <select id="modal-baixa-conta" class="w-full px-3 py-2 rounded-xl bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
        {% for c in d.contas %}
        <option value="{{ c.id }}">{{ c.icone }} {{ c.nome }} (R$ {{ c.saldo_atual | moeda }})</option>
        {% endfor %}
      </select>
    </div>

    <div class="flex items-center justify-end gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
      <button type="button" onclick="fecharModalBaixa()" class="px-3.5 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-xs font-bold text-slate-600 dark:text-slate-300">
        Cancelar
      </button>
      <button type="button" id="modal-btn-confirmar" class="px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs shadow-md">
        Confirmar Pagamento
      </button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 2: DETALHES DE COMPOSIÇÃO DE ENTRADAS ]                       -->
<!-- ===================================================================== -->
<div id="modal-composicao-entradas" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-md p-5 shadow-2xl space-y-4">
    <div class="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
      <div class="flex items-center gap-2">
        <span class="text-xl">🟢</span>
        <h3 class="font-extrabold text-sm text-slate-900 dark:text-white">Composição de Entradas ({{ d.mes_nome }}/{{ d.ano }})</h3>
      </div>
      <button type="button" onclick="fecharModalComposicaoEntradas()" class="text-slate-400 hover:text-slate-600 text-sm">✕</button>
    </div>

    <!-- Resumo dos Totais -->
    <div class="grid grid-cols-2 gap-2 text-xs">
      <div class="p-2.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-900/60">
        <span class="text-[10px] text-emerald-600 dark:text-emerald-400 font-bold block uppercase">Renda Trabalho</span>
        <span class="font-black text-sm text-emerald-700 dark:text-emerald-300">R$ {{ d.detalhes_entradas.trabalho_total | moeda }}</span>
      </div>
      <div class="p-2.5 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-900/60">
        <span class="text-[10px] text-amber-600 dark:text-amber-400 font-bold block uppercase">Empréstimos / Outras</span>
        <span class="font-black text-sm text-amber-700 dark:text-amber-300">R$ {{ d.detalhes_entradas.emprestimos_total | moeda }}</span>
      </div>
    </div>

    <!-- Produção Oikos Drive -->
    <div class="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800/50 border border-slate-200/80 dark:border-slate-700/80 text-xs flex items-center justify-between">
      <div>
        <span class="font-bold text-slate-800 dark:text-slate-200 block">Produção Operacional Oikos Drive</span>
        <span class="text-[10px] text-slate-400">Atividade bruta acumulada no mês</span>
      </div>
      <span class="font-black text-amber-600 dark:text-amber-400">R$ {{ d.fat_99_mes | moeda }}</span>
    </div>

    <!-- Lista de Entradas Recebidas -->
    <div>
      <h4 class="text-xs font-bold text-slate-700 dark:text-slate-300 mb-1.5">Lançamentos Financeiros Recebidos:</h4>
      <div class="max-h-40 overflow-y-auto space-y-1 pr-1">
        {% if d.detalhes_entradas.itens %}
          {% for r in d.detalhes_entradas.itens %}
          <div class="p-2 rounded-lg bg-slate-50 dark:bg-slate-800/40 border border-slate-100 dark:border-slate-800 flex items-center justify-between text-xs">
            <div class="truncate">
              <span class="font-bold text-slate-800 dark:text-slate-200 block truncate">{{ r.descricao }}</span>
              <span class="text-[10px] text-slate-400">{{ r.data }} • {{ r.categoria }}</span>
            </div>
            <span class="font-extrabold text-emerald-600 dark:text-emerald-400 shrink-0">R$ {{ r.valor | moeda }}</span>
          </div>
          {% endfor %}
        {% else %}
          <p class="text-xs text-slate-400 py-3 text-center">Nenhuma receita externa recebida registrada no mês.</p>
        {% endif %}
      </div>
    </div>

    <p class="text-[10px] text-slate-400 leading-snug">
      * Transferências internas entre contas não são consideradas novas receitas.
    </p>

    <div class="pt-2 border-t border-slate-100 dark:border-slate-800 flex justify-end">
      <button type="button" onclick="fecharModalComposicaoEntradas()" class="px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 text-xs font-bold text-slate-700 dark:text-slate-300">
        Fechar
      </button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 3: INFORMAÇÕES SOBRE O SALDO E PROJEÇÃO ]                     -->
<!-- ===================================================================== -->
<div id="modal-info-saldo" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-sm p-5 shadow-2xl space-y-3">
    <div class="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
      <div class="flex items-center gap-2">
        <span class="text-xl">🏦</span>
        <h3 class="font-extrabold text-sm text-slate-900 dark:text-white">Critério de Saldo & Projeção</h3>
      </div>
      <button type="button" onclick="fecharModalInfoSaldo()" class="text-slate-400 hover:text-slate-600 text-sm">✕</button>
    </div>

    <div class="space-y-2 text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
      <p>
        <strong>Saldo Atual:</strong> R$ {{ d.saldo_caixa | moeda }} consolidado de todas as contas ativas livres na data-base de {{ d.hoje_formatado }}.
      </p>
      <p>
        <strong>Histórico Realizado:</strong> Calculado rigorosamente dia a dia a partir dos saldos conciliados e transações liquidadas.
      </p>
      <p>
        <strong>Projeção Futura (7 dias):</strong> Aplica exclusivamente despesas e receitas pendentes cadastradas para datas futuras, sem descontar pagamentos já refletidos no saldo atual.
      </p>
    </div>

    <div class="pt-2 border-t border-slate-100 dark:border-slate-800 flex justify-end">
      <button type="button" onclick="fecharModalInfoSaldo()" class="px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 text-xs font-bold text-slate-700 dark:text-slate-300">
        Entendido
      </button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ SCRIPTS JS ESPECÍFICOS DA VISÃO GERAL ]                             -->
<!-- ===================================================================== -->
<script>
  let modalBaixaId = null;

  function abrirModalBaixa(id, desc, val, contaNome, contaId) {
    modalBaixaId = id;
    const mDesc = document.getElementById('modal-desc');
    const mVal = document.getElementById('modal-valor');
    const mConta = document.getElementById('modal-baixa-conta');
    if (mDesc) mDesc.textContent = desc;
    if (mVal) mVal.textContent = 'R$ ' + parseFloat(val).toLocaleString('pt-BR', { minimumFractionDigits: 2 });
    if (mConta && contaId) mConta.value = contaId;

    const btn = document.getElementById('modal-btn-confirmar');
    if (btn) {
      btn.onclick = () => executarBaixaContaIndex(id, desc, val);
    }
    document.getElementById('modal-baixa').classList.remove('hidden');
  }

  function fecharModalBaixa() {
    document.getElementById('modal-baixa').classList.add('hidden');
    modalBaixaId = null;
  }

  async function executarBaixaContaIndex(id, desc, val) {
    const btn = document.getElementById('modal-btn-confirmar');
    btn.disabled = true;
    btn.textContent = 'Processando...';

    const cid = document.getElementById('modal-baixa-conta').value;
    const fd = new FormData();
    fd.append('conta_id', cid);

    try {
      const res = await fetch(`/api/baixa/${id}`, { method: 'POST', body: fd });
      const json = await res.json();
      if (json.sucesso) {
        fecharModalBaixa();
        const linha = document.getElementById(`linha-conta-index-${id}`);
        if (linha) linha.style.display = 'none';

        showToast(
          'Pagamento Registrado',
          `"${desc}" liquidado com sucesso!`,
          false,
          'Desfazer',
          () => executarReversaoPagamentoIndex(id, desc, val)
        );
      } else {
        showToast('Erro no Pagamento', json.erro || 'Falha ao registrar pagamento', true);
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
    } finally {
      btn.disabled = false;
      btn.textContent = 'Confirmar Pagamento';
    }
  }

  async function executarReversaoPagamentoIndex(id, desc, val) {
    try {
      const res = await fetch(`/api/pagamento/desfazer/${id}`, { method: 'POST' });
      const json = await res.json();
      if (json.sucesso) {
        showToast('Pagamento Desfeito', `Lançamento "${desc}" retornado para pendente.`);
        const linha = document.getElementById(`linha-conta-index-${id}`);
        if (linha) linha.style.display = 'flex';
      } else {
        showToast('Erro ao Reverter', json.erro || 'Não foi possível reverter', true);
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
    }
  }

  function toggleDropdownAcoesIndex(e, id) {
    e.stopPropagation();
    const dropdown = document.getElementById(`dropdown-index-${id}`);
    document.querySelectorAll('[id^="dropdown-index-"]').forEach(d => {
      if (d !== dropdown) d.classList.add('hidden');
    });
    if (dropdown) dropdown.classList.toggle('hidden');
  }

  async function confirmarExclusaoIndex(id, desc, val, data) {
    if (!confirm(`Deseja excluir "${desc}"?`)) return;
    try {
      const res = await fetch('/contas/excluir', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transacao_id: id, escopo: 'pontual' })
      });
      const json = await res.json();
      if (json.sucesso) {
        showToast('Lançamento Excluído', json.mensagem);
        const linha = document.getElementById(`linha-conta-index-${id}`);
        if (linha) linha.remove();
      } else {
        showToast('Erro ao Excluir', json.erro || 'Falha na exclusão', true);
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
    }
  }

  function alternarRoscaCategorias(tipo) {
    const vPagas = document.getElementById('visao-rosca-pagas');
    const vTodas = document.getElementById('visao-rosca-todas');
    const bPagas = document.getElementById('btn-rosca-pagas');
    const bTodas = document.getElementById('btn-rosca-todas');
    const lblTot = document.getElementById('label-total-rosca');

    if (tipo === 'todas') {
      vPagas.classList.add('hidden');
      vTodas.classList.remove('hidden');
      bTodas.className = 'px-2 py-0.5 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs cursor-pointer';
      bPagas.className = 'px-2 py-0.5 rounded-md text-slate-500 dark:text-slate-400 hover:text-slate-800 cursor-pointer';
      if (lblTot) lblTot.textContent = '{{ d.gastos_categoria.todas.total | moeda }}';
    } else {
      vTodas.classList.add('hidden');
      vPagas.classList.remove('hidden');
      bPagas.className = 'px-2 py-0.5 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs cursor-pointer';
      bTodas.className = 'px-2 py-0.5 rounded-md text-slate-500 dark:text-slate-400 hover:text-slate-800 cursor-pointer';
      if (lblTot) lblTot.textContent = '{{ d.gastos_categoria.pagas.total | moeda }}';
    }
  }

  function alternarSecaoAnual() {
    const corpo = document.getElementById('corpo-secao-anual');
    const icone = document.getElementById('icone-chevron-anual');
    if (corpo) {
      corpo.classList.toggle('hidden');
      if (icone) {
        icone.style.transform = corpo.classList.contains('hidden') ? 'rotate(0deg)' : 'rotate(180deg)';
      }
    }
  }

  function abrirModalComposicaoEntradas() {
    document.getElementById('modal-composicao-entradas').classList.remove('hidden');
  }

  function fecharModalComposicaoEntradas() {
    document.getElementById('modal-composicao-entradas').classList.add('hidden');
  }

  function abrirModalInfoSaldo() {
    document.getElementById('modal-info-saldo').classList.remove('hidden');
  }

  function fecharModalInfoSaldo() {
    document.getElementById('modal-info-saldo').classList.add('hidden');
  }
</script>
{% endblock %}
'''

with open("templates/index.html", "w", encoding="utf-8") as f:
    f.write(novo_index_html.strip() + "\n")

print("templates/index.html reescrito com sucesso no novo layout compacto de 3 colunas!")

