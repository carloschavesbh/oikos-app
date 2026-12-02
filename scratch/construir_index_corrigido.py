# Script para gerar templates/index.html corrigido e validado com todas as diretrizes

index_content = """{% extends "base.html" %}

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

    <!-- Ações Rápidas do Topo (Sem duplicação do botão 'Nova Transação') -->
    <div class="flex items-center gap-2">
      <a href="/lancamentos"
         class="touch-target px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-bold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition flex items-center gap-1.5">
        <span>Extrato Completo →</span>
      </a>
      <a href="/contas"
         class="touch-target px-3 py-1.5 rounded-xl border border-slate-200 dark:border-slate-700 text-xs font-bold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition flex items-center gap-1.5">
        <span>Contas →</span>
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
            {{ d.saldo_caixa | moeda }}
          </div>
          <span class="text-[11px] font-medium text-slate-500 dark:text-slate-400">
            Base: {{ d.hoje_formatado }}
          </span>
        </div>
      </div>

      <!-- Sparkline / Gráfico de Evolução (Histórico 7d Realizado + Projeção 7d Determinística) -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80">
        <div class="flex items-center justify-between text-[10px] text-slate-500 dark:text-slate-400 font-semibold mb-1">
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

        <div class="flex items-center justify-between text-[9px] text-slate-500 dark:text-slate-400 mt-1 font-mono">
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
          <div class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
            {{ d.detalhes_entradas.total_recebido | moeda }}
          </div>
          <span class="text-[11px] font-medium text-emerald-600 dark:text-emerald-400">
            Recebido em Caixa
          </span>
        </div>
      </div>

      <!-- Discriminação de Origem (Trabalho vs Empréstimos/Outras) -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80 space-y-1.5">
        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Trabalho / Operação:
          </span>
          <span class="font-bold text-slate-900 dark:text-white">
            {{ d.detalhes_entradas.trabalho_total | moeda }}
          </span>
        </div>

        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Outras / Empréstimos:
          </span>
          <span class="font-bold text-slate-900 dark:text-white">
            {{ d.detalhes_entradas.emprestimos_total | moeda }}
          </span>
        </div>

        {% if d.receita_prevista > 0 %}
        <div class="flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400 pt-1 border-t border-dashed border-slate-100 dark:border-slate-800">
          <span>Previsto a receber no mês:</span>
          <span class="font-bold text-sky-600 dark:text-sky-400">{{ d.receita_prevista | moeda }}</span>
        </div>
        {% endif %}

        <div class="pt-1 flex items-center justify-between">
          <button type="button" onclick="abrirModalComposicaoEntradas()"
                  class="text-[11px] font-bold text-emerald-600 dark:text-emerald-400 hover:underline cursor-pointer flex items-center gap-1">
            <span>ⓘ Ver Composição e Produção 99</span>
          </button>
          <a href="/planejamento" class="text-[11px] text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200">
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
            {{ d.despesa_mensal | moeda }}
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
            {{ d.despesas_pagas | moeda }}
          </span>
        </div>

        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1">
            <span class="w-1.5 h-1.5 rounded-full bg-rose-500"></span> A pagar / pendentes:
          </span>
          <span class="font-bold text-rose-600 dark:text-rose-400">
            {{ d.despesas_pendentes | moeda }}
          </span>
        </div>

        <!-- Barra de Progresso de Execução -->
        <div class="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden mt-1">
          {% set pct_pago = ((d.despesas_pagas / d.despesa_mensal) * 100) if d.despesa_mensal > 0 else 0 %}
          <div class="bg-emerald-500 h-1.5 rounded-full transition-all duration-300" style="width: {{ pct_pago | round(1) }}%"></div>
        </div>

        <div class="pt-1 flex items-center justify-between text-[11px]">
          <span class="text-slate-500 dark:text-slate-400 font-semibold">{{ pct_pago | pct_br }} liquidado</span>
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
            <button type="button" onclick="abrirModalInfoPatrimonio()" aria-label="Informações sobre o cálculo do patrimônio"
                    class="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 text-xs cursor-pointer p-0.5 rounded transition">
              ⓘ
            </button>
          </div>
          <a href="/patrimonio" class="text-[11px] font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Meu Patrimônio →
          </a>
        </div>

        <div class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">
          {{ d.resumo_patrimonio.patrimonio_liquido | moeda if d.resumo_patrimonio else '0,00' }}
        </div>
      </div>

      <!-- Ativos e Passivos estruturais sem texto de implementação -->
      <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80 space-y-1.5">
        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300">Ativos Totais (Bens + Saldos):</span>
          <span class="font-bold text-emerald-600 dark:text-emerald-400">
            {{ d.resumo_patrimonio.total_ativos | moeda if d.resumo_patrimonio else '0,00' }}
          </span>
        </div>

        <div class="flex items-center justify-between text-xs">
          <span class="text-slate-600 dark:text-slate-300">Passivos Consolidados (Dívidas):</span>
          <span class="font-bold text-rose-600 dark:text-rose-400">
            {{ d.resumo_patrimonio.total_passivos | moeda if d.resumo_patrimonio else '0,00' }}
          </span>
        </div>

        <div class="pt-1 flex items-center justify-between text-[11px]">
          <span class="text-slate-500 dark:text-slate-400">Estrutura Patrimonial</span>
          <a href="/bens" class="text-slate-500 dark:text-slate-400 hover:text-slate-700 dark:hover:text-slate-200">
            Meus Bens →
          </a>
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

          <!-- Seletor Pagas / Todas -->
          <div class="flex items-center bg-slate-100 dark:bg-slate-800 p-0.5 rounded-lg text-[10px] font-bold">
            <button type="button" onclick="alternarRoscaCategorias('pagas')" id="btn-rosca-pagas"
                    class="px-2 py-0.5 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs cursor-pointer">
              Pagas
            </button>
            <button type="button" onclick="alternarRoscaCategorias('todas')" id="btn-rosca-todas"
                    class="px-2 py-0.5 rounded-md text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 cursor-pointer">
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
                <span class="font-bold shrink-0 text-slate-900 dark:text-white">{{ c.valor | moeda }}</span>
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
                <span class="font-bold shrink-0 text-slate-900 dark:text-white">{{ c.valor | moeda }}</span>
              </div>
              {% endfor %}
            </div>
          </div>
          {% else %}
          <p class="text-xs text-slate-400 py-4 text-center">Nenhuma despesa cadastrada no mês.</p>
          {% endif %}
        </div>

        <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
          <span class="text-slate-500 dark:text-slate-400">Total: <span id="label-total-rosca" class="font-bold text-slate-800 dark:text-slate-200">{{ d.gastos_categoria.pagas.total | moeda }}</span></span>
          <a href="/planejamento" class="text-sky-600 dark:text-sky-400 font-bold hover:underline">
            Categorias →
          </a>
        </div>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 6: MINHAS CONTAS (SALDOS LIVRES DISPONÍVEIS) - INDEPENDENTE  -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-2">
          <div class="flex items-center gap-1.5">
            <span class="text-base">🏦</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Minhas Contas</span>
          </div>
          <a href="/contas" class="text-[11px] font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Gerenciar →
          </a>
        </div>

        <!-- Lista de Saldos Livres (Mercado Pago, Carteira, 99Pay) -->
        <div class="space-y-2 mt-2">
          <!-- Mercado Pago -->
          <div class="flex items-center justify-between text-xs p-1.5 rounded-xl bg-slate-50 dark:bg-slate-800/40">
            <div class="flex items-center gap-2 truncate">
              <span class="text-sm">🌐</span>
              <span class="font-semibold text-slate-800 dark:text-slate-200 truncate">Mercado Pago</span>
            </div>
            <span class="font-bold text-emerald-600 dark:text-emerald-400">{{ d.mp_saldo | moeda }}</span>
          </div>

          <!-- Carteira / Dinheiro -->
          <div class="flex items-center justify-between text-xs p-1.5 rounded-xl bg-slate-50 dark:bg-slate-800/40">
            <div class="flex items-center gap-2 truncate">
              <span class="text-sm">💵</span>
              <span class="font-semibold text-slate-800 dark:text-slate-200 truncate">Carteira (Dinheiro)</span>
            </div>
            <span class="font-bold text-emerald-600 dark:text-emerald-400">{{ d.cart_saldo | moeda }}</span>
          </div>

          <!-- 99Pay -->
          <div class="flex items-center justify-between text-xs p-1.5 rounded-xl bg-slate-50 dark:bg-slate-800/40">
            <div class="flex items-center gap-2 truncate">
              <span class="text-sm">🚕</span>
              <span class="font-semibold text-slate-800 dark:text-slate-200 truncate">99Pay (Ganhos 99)</span>
            </div>
            <span class="font-bold text-emerald-600 dark:text-emerald-400">{{ d.pay99_saldo | moeda }}</span>
          </div>
        </div>
      </div>

      <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
        <span class="text-slate-500 dark:text-slate-400">Total em Contas:</span>
        <span class="font-extrabold text-emerald-600 dark:text-emerald-400">{{ d.saldo_caixa | moeda }}</span>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 7: CARTÕES DE CRÉDITO (OBRIGAÇÕES & LIMITE) - INDEPENDENTE   -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-2">
          <div class="flex items-center gap-1.5">
            <span class="text-base">💳</span>
            <span class="text-xs font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">Cartões de Crédito</span>
          </div>
          <a href="/cartoes" class="text-[11px] font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Ver Faturas →
          </a>
        </div>

        {% if d.cartao %}
        <div class="space-y-2 mt-2">
          <div class="flex items-center justify-between text-xs">
            <span class="text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
              <span>💳</span> {{ d.cartao.nome }} ({{ d.cartao.bandeira }})
            </span>
            <span class="text-[10px] text-slate-500 dark:text-slate-400">Venc. dia {{ d.cartao.dia_vencimento }}</span>
          </div>

          <div class="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800/40 border border-slate-100 dark:border-slate-800 space-y-1.5">
            <div class="flex items-center justify-between text-xs">
              <span class="text-slate-600 dark:text-slate-300">Gastos no Mês:</span>
              <span class="font-bold text-rose-600 dark:text-rose-400">
                {{ (d.cartao.limite_total - d.cartao.limite_disponivel) | moeda }}
              </span>
            </div>

            <div class="flex items-center justify-between text-xs pt-1 border-t border-dashed border-slate-200 dark:border-slate-700/60">
              <span class="text-slate-600 dark:text-slate-300">Limite Disponível:</span>
              <span class="font-extrabold text-emerald-600 dark:text-emerald-400">
                {{ d.cartao.limite_disponivel | moeda }}
              </span>
            </div>
          </div>
        </div>
        {% else %}
        <p class="text-xs text-slate-400 py-4 text-center">Nenhum cartão cadastrado.</p>
        {% endif %}
      </div>

      <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
        <span class="text-slate-500 dark:text-slate-400">Limite Total: {{ d.cartao.limite_total | moeda if d.cartao else '0,00' }}</span>
        <a href="/cartoes" class="font-bold text-sky-600 dark:text-sky-400 hover:underline">
          Detalhes →
        </a>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 8: PAGA LEVE (RESUMO PRÓPRIO E ACESSO DIRETO) - INDEPENDENTE  -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
      <div>
        <div class="flex items-center justify-between gap-2 mb-2">
          <div class="flex items-center gap-1.5">
            <span class="text-base">⚡</span>
            <span class="text-xs font-bold uppercase tracking-wider text-purple-600 dark:text-purple-400">Paga Leve</span>
          </div>
          <a href="/pagaleve" class="text-[11px] font-bold text-purple-600 dark:text-purple-400 hover:underline">
            Acessar Aba →
          </a>
        </div>

        <div class="space-y-2 mt-2">
          <div class="p-2.5 rounded-xl bg-purple-50/60 dark:bg-purple-950/30 border border-purple-100 dark:border-purple-900/40 space-y-1.5">
            <div class="flex items-center justify-between text-xs">
              <span class="text-slate-700 dark:text-slate-300 font-medium">Parcelas deste Mês:</span>
              <span class="font-extrabold text-purple-600 dark:text-purple-400">
                {{ d.pagaleve_resumo.mes_valor | moeda }}
              </span>
            </div>
            <div class="flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400">
              <span>Quantidade no mês:</span>
              <span>{{ d.pagaleve_resumo.mes_qtd }} parcela(s)</span>
            </div>
          </div>

          <div class="flex items-center justify-between text-xs px-1 text-slate-600 dark:text-slate-300">
            <span>Total Geral a Pagar:</span>
            <span class="font-bold text-slate-900 dark:text-white">{{ d.pagaleve_resumo.total_valor | moeda }}</span>
          </div>
        </div>
      </div>

      <div class="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-[11px]">
        <span class="text-slate-500 dark:text-slate-400">Ref. Limite: {{ d.pagaleve_resumo.limite_carlos | moeda }}</span>
        <a href="/pagaleve" class="font-bold text-purple-600 dark:text-purple-400 hover:underline">
          Ver Compras →
        </a>
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 9: FOCO DO DIA & METAS (OIKOS DRIVE + MISSÃO)                -->
    <!-- ----------------------------------------------------------------- -->
    <div class="bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs flex flex-col justify-between">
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

        <!-- Meta 99 Hoje com formatação em PT-BR -->
        <div class="space-y-2">
          <div class="flex items-baseline justify-between text-xs">
            <span class="text-slate-600 dark:text-slate-300">Meta Bruta Hoje:</span>
            <span class="font-extrabold text-slate-900 dark:text-white">
              {{ d.meta_bruta_hoje | moeda }} ({{ d.horas_hoje_meta | horas_br }})
            </span>
          </div>

          <div class="flex items-baseline justify-between text-xs">
            <span class="text-slate-600 dark:text-slate-300">Produzido Hoje:</span>
            <span class="font-extrabold text-amber-600 dark:text-amber-400">
              {{ d.bruto_hoje | moeda }} ({{ d.horas_hoje_real | horas_br }})
            </span>
          </div>

          <div class="w-full bg-slate-100 dark:bg-slate-800 rounded-full h-1.5 overflow-hidden">
            <div class="bg-amber-500 h-1.5 rounded-full" style="width: {{ [d.pct_meta_hoje, 100] | min }}%"></div>
          </div>

          <div class="flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400">
            <span>{{ d.pct_meta_hoje | pct_br }} da meta</span>
            <span>Falta: {{ d.restante_meta_hoje | moeda }}</span>
          </div>
        </div>

        <!-- Missão Ativa da Semana -->
        {% if d.missao and d.missao.tem_missao %}
        <div class="mt-3 pt-3 border-t border-slate-100 dark:border-slate-800/80">
          <div class="flex items-center justify-between text-xs font-bold text-slate-800 dark:text-slate-200 mb-1">
            <span class="flex items-center gap-1">
              <span>🎯</span> {{ d.missao.nome }}
            </span>
            <span class="text-emerald-600 dark:text-emerald-400">{{ d.missao.valor_acumulado | moeda }}</span>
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
    <!-- CARD 10: CONTAS IMEDIATAS (HOJE + ATRASADAS COM AÇÕES COMPACTAS)  -->
    <!-- ----------------------------------------------------------------- -->
    <div class="col-span-1 md:col-span-2 lg:col-span-3 bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs">
      <div class="flex items-center justify-between gap-2 mb-3 pb-2 border-b border-slate-100 dark:border-slate-800/80">
        <div class="flex items-center gap-2">
          <span class="text-base">⏰</span>
          <h3 class="font-extrabold text-sm text-slate-900 dark:text-white">Contas Imediatas</h3>
          <span class="text-xs text-slate-500 dark:text-slate-400">({{ d.vence_hoje | length + d.atrasadas | length }} pendentes)</span>
        </div>
        <div class="flex items-center gap-2">
          {% if d.tot_atrasadas > 0 %}
          <span class="text-xs font-bold text-rose-600 dark:text-rose-400">
            Atrasadas: {{ d.tot_atrasadas | moeda }}
          </span>
          {% endif %}
          <a href="/lancamentos" class="text-xs font-bold text-sky-600 dark:text-sky-400 hover:underline">
            Todas as Contas →
          </a>
        </div>
      </div>

      <!-- Lista de Contas Imediatas -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
        {% set todas_imediatas = d.atrasadas + d.vence_hoje %}
        {% if todas_imediatas %}
          {% for item in todas_imediatas[:6] %}
          <div id="linha-conta-index-{{ item.id }}" class="flex items-center justify-between gap-2 p-2.5 rounded-xl bg-slate-50 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800 transition">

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
                <span class="text-[10px] text-slate-500 dark:text-slate-400">{{ item.categoria }} • Venc. {{ item.data }}</span>
              </div>
            </div>

            <!-- Valor e Ações Compactas -->
            <div class="flex items-center gap-2 shrink-0">
              <span class="font-extrabold text-xs text-slate-900 dark:text-white">{{ item.valor | moeda }}</span>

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
          <div class="col-span-2 py-6 text-center text-slate-400">
            <span class="text-2xl block mb-1">🎉</span>
            <span class="text-xs font-semibold text-slate-600 dark:text-slate-300">Tudo em dia! Nenhuma conta pendente para hoje ou em atraso.</span>
          </div>
        {% endif %}
      </div>
    </div>

    <!-- ----------------------------------------------------------------- -->
    <!-- CARD 11: CALENDÁRIO ANUAL & RESERVAS (RECOLHÍVEL, COMPACTO)       -->
    <!-- ----------------------------------------------------------------- -->
    {% if d.resumo_despesas_anuais %}
    <div class="col-span-1 md:col-span-2 lg:col-span-3 bg-white dark:bg-slate-900 border border-slate-200/80 dark:border-slate-800 rounded-2xl p-4 shadow-xs">
      <div class="flex items-center justify-between cursor-pointer select-none" onclick="alternarSecaoAnual()">
        <div class="flex items-center gap-2">
          <span class="text-base">📅</span>
          <div>
            <h4 class="font-extrabold text-xs sm:text-sm text-slate-900 dark:text-white">Despesas Anuais & Cobertura de Reservas</h4>
            <p class="text-[11px] text-slate-500 dark:text-slate-400">Taxa Global: {{ d.resumo_despesas_anuais.taxa_cobertura | pct_br }} • Previsto no Ano: {{ d.resumo_despesas_anuais.total_previsto | moeda }}</p>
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
              <span>{{ despesa.valor_previsto | moeda }}</span>
            </div>
            <div class="flex items-center justify-between text-[11px] text-slate-500 dark:text-slate-400">
              <span>Mês {{ despesa.mes_alvo }}</span>
              <span class="text-emerald-600 dark:text-emerald-400 font-semibold">{{ despesa.taxa_cobertura | pct_br }} reservado</span>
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
      <h3 class="text-base font-extrabold text-slate-900 dark:text-white mt-1">Registrar Pagamento</h3>
      <p id="modal-baixa-desc" class="text-xs text-slate-500 dark:text-slate-400 truncate mt-0.5 font-medium"></p>
    </div>

    <form id="form-baixa-conta" onsubmit="submeterBaixaConta(event)" class="space-y-3">
      <input type="hidden" id="modal-baixa-id" name="id">

      <div>
        <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Valor Efetivamente Pago</label>
        <div class="relative">
          <span class="absolute left-3 top-2.5 text-xs font-bold text-slate-400">R$</span>
          <input type="text" id="modal-baixa-valor" name="valor" required
                 oninput="mascaraMoedaModal(this)"
                 class="w-full pl-9 pr-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-sm font-bold focus:ring-2 focus:ring-emerald-500 focus:outline-none">
        </div>
      </div>

      <div>
        <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Data do Pagamento</label>
        <input type="date" id="modal-baixa-data" name="data" required value="{{ d.hoje_str }}"
               class="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs font-semibold focus:ring-2 focus:ring-emerald-500 focus:outline-none">
      </div>

      <div>
        <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Conta de Saída (Débito)</label>
        <select id="modal-baixa-conta" name="conta" required
                class="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs font-semibold focus:ring-2 focus:ring-emerald-500 focus:outline-none">
          {% for c in d.contas %}
          <option value="{{ c.nome }}" {% if 'mercado' in c.nome.lower() %}selected{% endif %}>
            {{ c.icone }} {{ c.nome }} ({{ c.saldo_atual | moeda }})
          </option>
          {% endfor %}
        </select>
      </div>

      <div class="pt-2 flex items-center justify-end gap-2 border-t border-slate-100 dark:border-slate-800">
        <button type="button" onclick="fecharModalBaixa()"
                class="touch-target px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 text-xs font-bold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition">
          Cancelar
        </button>
        <button type="submit" id="btn-confirmar-baixa"
                class="touch-target px-4 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-extrabold text-xs shadow-md transition">
          Confirmar Baixa
        </button>
      </div>
    </form>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 2: INFORMAÇÕES DO SALDO E METODOLOGIA ]                      -->
<!-- ===================================================================== -->
<div id="modal-info-saldo" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-md p-5 shadow-2xl space-y-3">
    <div class="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
      <h3 class="font-extrabold text-sm text-slate-900 dark:text-white flex items-center gap-2">
        <span>🏦</span> Metodologia do Saldo em Caixa
      </h3>
      <button onclick="fecharModalInfoSaldo()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white text-xs font-bold p-1">✕</button>
    </div>
    <div class="space-y-2 text-xs text-slate-600 dark:text-slate-300">
      <p>
        O Saldo em Caixa Consolidado representa a soma do dinheiro líquido imediatamente disponível em suas contas correntes e carteira física:
      </p>
      <ul class="list-disc list-inside space-y-1 pl-1 text-[11px] text-slate-500 dark:text-slate-400">
        <li><strong>Mercado Pago:</strong> Conta corrente principal para despesas cotidianas.</li>
        <li><strong>Carteira:</strong> Numerário em espécie livre.</li>
        <li><strong>99Pay:</strong> Conta operacional para recebimento de corridas da 99.</li>
      </ul>
      <p class="pt-1 text-[11px] text-slate-500 dark:text-slate-400">
        Valores alocados em cofrinhos e objetivos são reservas com finalidade e não entram no caixa de giro imediato.
      </p>
    </div>
    <div class="pt-2 text-right">
      <button onclick="fecharModalInfoSaldo()" class="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-bold">Entendido</button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 3: INFORMAÇÕES DE PATRIMÔNIO ]                                -->
<!-- ===================================================================== -->
<div id="modal-info-patrimonio" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-md p-5 shadow-2xl space-y-3">
    <div class="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
      <h3 class="font-extrabold text-sm text-slate-900 dark:text-white flex items-center gap-2">
        <span>💎</span> Estrutura do Patrimônio Líquido
      </h3>
      <button onclick="fecharModalInfoPatrimonio()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white text-xs font-bold p-1">✕</button>
    </div>
    <div class="space-y-2 text-xs text-slate-600 dark:text-slate-300">
      <p>
        O <strong>Patrimônio Líquido</strong> reflete sua solidez financeira estrutural (Total de Ativos menos Total de Passivos):
      </p>
      <ul class="list-disc list-inside space-y-1 pl-1 text-[11px] text-slate-500 dark:text-slate-400">
        <li><strong>Ativos Totais:</strong> Veículos, bens duráveis, saldos em contas e reservas alocadas.</li>
        <li><strong>Passivos Estruturais:</strong> Financiamentos, empréstimos bancários e dívidas de longo prazo.</li>
      </ul>
      <p class="pt-1 text-[11px] text-slate-500 dark:text-slate-400">
        Contas correntes de consumo mensal (água, luz, assinaturas e internet) pertencem exclusivamente ao orçamento e contas a pagar do mês, não depreciando sua riqueza estrutural.
      </p>
    </div>
    <div class="pt-2 text-right">
      <button onclick="fecharModalInfoPatrimonio()" class="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-bold">Entendido</button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 4: INFORMAÇÕES DE DESPESAS ]                                  -->
<!-- ===================================================================== -->
<div id="modal-info-despesas" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-md p-5 shadow-2xl space-y-3">
    <div class="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
      <h3 class="font-extrabold text-sm text-slate-900 dark:text-white flex items-center gap-2">
        <span>🔴</span> Critério de Despesas do Mês
      </h3>
      <button onclick="fecharModalInfoDespesas()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white text-xs font-bold p-1">✕</button>
    </div>
    <div class="space-y-2 text-xs text-slate-600 dark:text-slate-300">
      <p>
        O total de despesas do mês soma todas as saídas liquidadas (já pagas) mais as despesas pendentes com vencimento previsto para o mês corrente.
      </p>
      <p class="text-[11px] text-slate-500 dark:text-slate-400">
        A barra de execução indica a porcentagem das despesas previstas que já foram efetivamente baixadas.
      </p>
    </div>
    <div class="pt-2 text-right">
      <button onclick="fecharModalInfoDespesas()" class="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-bold">Entendido</button>
    </div>
  </div>
</div>

<!-- ===================================================================== -->
<!-- [ MODAL 5: COMPOSIÇÃO DE ENTRADAS & PRODUÇÃO 99 ]                    -->
<!-- ===================================================================== -->
<div id="modal-composicao-entradas" class="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 hidden flex items-center justify-center p-4">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-3xl w-full max-w-lg p-5 shadow-2xl space-y-4">
    <div class="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
      <div>
        <h3 class="font-extrabold text-sm text-slate-900 dark:text-white flex items-center gap-2">
          <span>🟢</span> Composição das Entradas do Mês
        </h3>
        <p class="text-[11px] text-slate-500 dark:text-slate-400">Discriminação detalhada de receitas e atividade operacional</p>
      </div>
      <button onclick="fecharModalComposicaoEntradas()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white text-xs font-bold p-1">✕</button>
    </div>

    <div class="space-y-3">
      <!-- Bloco 1: Receitas Financeiras Reais -->
      <div class="p-3 rounded-2xl bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-800 space-y-2">
        <div class="flex items-center justify-between font-bold text-xs text-slate-800 dark:text-slate-200">
          <span>Entradas em Conta Recebidas:</span>
          <span class="text-emerald-600 dark:text-emerald-400 font-extrabold">{{ d.detalhes_entradas.total_recebido | moeda }}</span>
        </div>
        <div class="space-y-1 text-xs">
          <div class="flex items-center justify-between text-slate-600 dark:text-slate-300 pl-2 border-l-2 border-emerald-500">
            <span>Trabalho / Remuneração:</span>
            <span class="font-semibold">{{ d.detalhes_entradas.trabalho_total | moeda }}</span>
          </div>
          <div class="flex items-center justify-between text-slate-600 dark:text-slate-300 pl-2 border-l-2 border-amber-500">
            <span>Empréstimos / Outras Entradas:</span>
            <span class="font-semibold">{{ d.detalhes_entradas.emprestimos_total | moeda }}</span>
          </div>
        </div>
      </div>

      <!-- Bloco 2: Atividade Operacional Oikos Drive (99) -->
      <div class="p-3 rounded-2xl bg-amber-50/50 dark:bg-amber-950/20 border border-amber-100 dark:border-amber-900/40 space-y-2">
        <div class="flex items-center justify-between font-bold text-xs text-amber-900 dark:text-amber-300">
          <span class="flex items-center gap-1.5">
            <span>🚕</span> Produção Bruta 99 (Atividade Operacional):
          </span>
          <span class="font-extrabold text-amber-600 dark:text-amber-400">{{ d.fat_99_mes | moeda }}</span>
        </div>
        <p class="text-[11px] text-slate-500 dark:text-slate-400">
          Os ganhos de corridas no app 99 são registrados como produção de trabalho no Oikos Drive e ingressam no caixa à medida em que são transferidos ou compensados.
        </p>
      </div>

      <!-- Lista das Últimas Entradas Cadastradas -->
      <div>
        <h4 class="text-xs font-bold text-slate-700 dark:text-slate-300 mb-1.5">Lançamentos de Entrada no Mês:</h4>
        <div class="max-h-40 overflow-y-auto space-y-1.5 custom-scroll pr-1">
          {% for r in d.detalhes_entradas.itens %}
          <div class="flex items-center justify-between p-2 rounded-xl bg-slate-50 dark:bg-slate-800/40 text-xs">
            <div>
              <span class="font-bold text-slate-800 dark:text-slate-200 block">{{ r.descricao }}</span>
              <span class="text-[10px] text-slate-500 dark:text-slate-400">{{ r.categoria }} • {{ r.data }}</span>
            </div>
            <span class="font-bold text-emerald-600 dark:text-emerald-400">{{ r.valor | moeda }}</span>
          </div>
          {% else %}
          <p class="text-xs text-slate-400 py-3 text-center">Nenhuma entrada registrada no mês corrente.</p>
          {% endfor %}
        </div>
      </div>
    </div>

    <div class="pt-2 text-right">
      <button onclick="fecharModalComposicaoEntradas()" class="px-4 py-2 rounded-xl bg-emerald-600 text-white text-xs font-bold hover:bg-emerald-500 transition">
        Fechar
      </button>
    </div>
  </div>
</div>

<script>
  // Controle da Rosca de Categorias (Pagas vs Todas)
  function alternarRoscaCategorias(tipo) {
    const vPagas = document.getElementById('visao-rosca-pagas');
    const vTodas = document.getElementById('visao-rosca-todas');
    const btnPagas = document.getElementById('btn-rosca-pagas');
    const btnTodas = document.getElementById('btn-rosca-todas');
    const lblTotal = document.getElementById('label-total-rosca');

    if (tipo === 'pagas') {
      vPagas.classList.remove('hidden');
      vTodas.classList.add('hidden');
      btnPagas.className = 'px-2 py-0.5 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs cursor-pointer';
      btnTodas.className = 'px-2 py-0.5 rounded-md text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 cursor-pointer';
      if (lblTotal) lblTotal.textContent = '{{ d.gastos_categoria.pagas.total | moeda }}';
    } else {
      vPagas.classList.add('hidden');
      vTodas.classList.remove('hidden');
      btnTodas.className = 'px-2 py-0.5 rounded-md bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs cursor-pointer';
      btnPagas.className = 'px-2 py-0.5 rounded-md text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 cursor-pointer';
      if (lblTotal) lblTotal.textContent = '{{ d.gastos_categoria.todas.total | moeda }}';
    }
  }

  // Modais Informativos
  function abrirModalInfoSaldo() {
    document.getElementById('modal-info-saldo').classList.remove('hidden');
  }
  function fecharModalInfoSaldo() {
    document.getElementById('modal-info-saldo').classList.add('hidden');
  }

  function abrirModalInfoPatrimonio() {
    document.getElementById('modal-info-patrimonio').classList.remove('hidden');
  }
  function fecharModalInfoPatrimonio() {
    document.getElementById('modal-info-patrimonio').classList.add('hidden');
  }

  function abrirModalInfoDespesas() {
    document.getElementById('modal-info-despesas').classList.remove('hidden');
  }
  function fecharModalInfoDespesas() {
    document.getElementById('modal-info-despesas').classList.add('hidden');
  }

  function abrirModalComposicaoEntradas() {
    document.getElementById('modal-composicao-entradas').classList.remove('hidden');
  }
  function fecharModalComposicaoEntradas() {
    document.getElementById('modal-composicao-entradas').classList.add('hidden');
  }

  // Seção Anual
  function alternarSecaoAnual() {
    const corpo = document.getElementById('corpo-secao-anual');
    const chevron = document.getElementById('icone-chevron-anual');
    if (corpo.classList.contains('hidden')) {
      corpo.classList.remove('hidden');
      chevron.style.transform = 'rotate(180deg)';
    } else {
      corpo.classList.add('hidden');
      chevron.style.transform = 'rotate(0deg)';
    }
  }

  // Modal de Baixa de Conta
  function abrirModalBaixa(id, desc, val, contaNome, contaId) {
    document.getElementById('modal-baixa-id').value = id;
    document.getElementById('modal-baixa-desc').textContent = desc;

    let v = parseFloat(val) || 0;
    let partes = v.toFixed(2).split('.');
    let inteiro = partes[0].replace(/(\\d)(?=(\\d{3})+(?!\\d))/g, '$1.');
    document.getElementById('modal-baixa-valor').value = inteiro + ',' + partes[1];

    if (contaNome) {
      const sel = document.getElementById('modal-baixa-conta');
      for (let i = 0; i < sel.options.length; i++) {
        if (sel.options[i].value === contaNome) {
          sel.selectedIndex = i;
          break;
        }
      }
    }
    document.getElementById('modal-baixa').classList.remove('hidden');
  }

  function fecharModalBaixa() {
    document.getElementById('modal-baixa').classList.add('hidden');
  }

  function mascaraMoedaModal(input) {
    let v = input.value.replace(/\\D/g, '');
    v = (v / 100).toFixed(2) + '';
    v = v.replace('.', ',');
    v = v.replace(/(\\d)(?=(\\d{3})+(?!\\d))/g, '$1.');
    input.value = v;
  }

  async function submeterBaixaConta(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-confirmar-baixa');
    btn.disabled = true;
    btn.textContent = 'Baixando...';

    const id = document.getElementById('modal-baixa-id').value;
    const valorStr = document.getElementById('modal-baixa-valor').value.replace(/\\./g, '').replace(',', '.');
    const data = document.getElementById('modal-baixa-data').value;
    const conta = document.getElementById('modal-baixa-conta').value;

    const fd = new FormData();
    fd.append('valor_pago', valorStr);
    fd.append('data_pagamento', data);
    fd.append('conta', conta);

    try {
      const res = await fetch(`/api/lancamentos/${id}/baixar`, {
        method: 'POST',
        body: fd
      });
      const dataJson = await res.json();
      if (dataJson.sucesso) {
        showToast('Sucesso', dataJson.mensagem || 'Pagamento registrado com sucesso!');
        fecharModalBaixa();
        setTimeout(() => location.reload(), 800);
      } else {
        showToast('Erro', dataJson.erro || 'Falha ao registrar pagamento', true);
      }
    } catch (err) {
      showToast('Erro', err.message, true);
    } finally {
      btn.disabled = false;
      btn.textContent = 'Confirmar Baixa';
    }
  }

  // Dropdown de Ações '⋯'
  function toggleDropdownAcoesIndex(e, id) {
    e.stopPropagation();
    const menu = document.getElementById(`dropdown-index-${id}`);
    document.querySelectorAll('[id^="dropdown-index-"]').forEach(d => {
      if (d !== menu) d.classList.add('hidden');
    });
    if (menu) {
      menu.classList.toggle('hidden');
    }
  }

  document.addEventListener('click', () => {
    document.querySelectorAll('[id^="dropdown-index-"]').forEach(d => d.classList.add('hidden'));
  });

  async function confirmarExclusaoIndex(id, desc, val, data) {
    if (!confirm(`Deseja realmente cancelar ou excluir '${desc}' no valor de ${val}?`)) return;
    try {
      const res = await fetch(`/api/lancamentos/${id}/excluir`, { method: 'POST' });
      const dataJson = await res.json();
      if (dataJson.sucesso) {
        showToast('Excluído', dataJson.mensagem || 'Lançamento cancelado com sucesso!');
        setTimeout(() => location.reload(), 800);
      } else {
        showToast('Erro', dataJson.erro || 'Não foi possível excluir', true);
      }
    } catch (err) {
      showToast('Erro', err.message, true);
    }
  }
</script>
{% endblock %}
"""

with open('templates/index.html', 'w', encoding='utf-8') as f:
    f.write(index_content)

print("templates/index.html gerado com sucesso!")

