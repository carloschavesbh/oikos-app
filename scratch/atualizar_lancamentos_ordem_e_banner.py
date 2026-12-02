# -*- coding: utf-8 -*-
import re

with open("templates/lancamentos.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Remover o banner de contas atrasadas de meses anteriores
padrao_banner = r'<!-- BANNER DE CONTAS ATRASADAS DE MESES ANTERIORES -->\s*{% if qtd_atrasadas > 0 %}[\s\S]+?{% endif %}\s*'
match_banner = re.search(padrao_banner, html)
if match_banner:
    html = html[:match_banner.start()] + html[match_banner.end():]
    print("Banner de atrasadas removido com sucesso!")
else:
    print("Aviso: Banner de atrasadas não encontrado pelo regex!")

# 2. Atualizar a navegação de períodos com a ordem
alvo_ant = 'href="/lancamentos?mes={{ mes_ant }}&ano={{ ano_ant }}"'
subst_ant = 'href="/lancamentos?mes={{ mes_ant }}&ano={{ ano_ant }}{% if ordem_atual %}&ordem={{ ordem_atual }}{% endif %}"'
html = html.replace(alvo_ant, subst_ant)

alvo_prox = 'href="/lancamentos?mes={{ mes_prox }}&ano={{ ano_prox }}"'
subst_prox = 'href="/lancamentos?mes={{ mes_prox }}&ano={{ ano_prox }}{% if ordem_atual %}&ordem={{ ordem_atual }}{% endif %}"'
html = html.replace(alvo_prox, subst_prox)

alvo_mes_atual = 'href="/lancamentos"'
subst_mes_atual = 'href="/lancamentos{% if ordem_atual %}?ordem={{ ordem_atual }}{% endif %}"'
html = html.replace(alvo_mes_atual, subst_mes_atual, 1)

alvo_select = 'onchange="window.location.href=\'/lancamentos?periodo=\'+this.value"'
subst_select = 'onchange="navegarPeriodoComOrdem(this.value)"'
html = html.replace(alvo_select, subst_select)

# 3. Atualizar a barra de busca e filtros rápidos incluindo o controle de ordenação
alvo_barra = '''  <!-- BARRA DE PESQUISA & FILTROS RÁPIDOS -->
  <div class="bg-white dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800/80 rounded-2xl p-3 flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5 shadow-sm">
    <!-- Campo de Busca Rápida -->
    <div class="relative flex-grow">
      <span class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400 text-sm">
        🔍
      </span>
      <input type="text" id="filtro-busca" onkeyup="filtrarTabela()" placeholder="Buscar por descrição, categoria ou conta..." 
             class="w-full pl-9 pr-3 py-2 bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-slate-200 placeholder-slate-400 dark:placeholder-slate-500 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition">
    </div>

    <!-- Botões de Filtro -->
    <div class="flex items-center gap-1.5 overflow-x-auto custom-scroll pb-1 sm:pb-0 shrink-0">
      <button onclick="setFiltroTipo('todos')" id="btn-filtro-todos" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5">
        Todos
      </button>
      <button onclick="setFiltroTipo('despesa')" id="btn-filtro-despesa" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Despesas
      </button>
      <button onclick="setFiltroTipo('receita')" id="btn-filtro-receita" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Receitas
      </button>
      <button onclick="setFiltroStatus('pendente')" id="btn-filtro-pendente" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Pendentes
      </button>
      <button onclick="setFiltroStatus('pago')" id="btn-filtro-pago" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Pagas
      </button>
      <button onclick="setFiltroStatus('atrasadas')" id="btn-filtro-atrasadas" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-amber-600 dark:text-amber-400 hover:text-amber-500 border border-transparent flex items-center gap-1.5">
        <span>⚠️ Atrasadas</span>
        {% if qtd_atrasadas > 0 %}
        <span class="px-1.5 py-0.2 rounded-full text-[10px] font-black bg-rose-500 text-white">{{ qtd_atrasadas }}</span>
        {% endif %}
      </button>
      <button onclick="setFiltroPagaLeve()" id="btn-filtro-pagaleve" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-purple-600 dark:text-purple-400 hover:text-purple-500 border border-transparent flex items-center gap-1.5">
        <span>🛍️ Paga Leve</span>
      </button>
    </div>
  </div>'''

subst_barra = '''  <!-- BARRA DE PESQUISA, FILTROS & ORDENAÇÃO -->
  <div class="bg-white dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800/80 rounded-2xl p-3 flex flex-col gap-2.5 shadow-sm">
    <div class="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2.5">
      <!-- Campo de Busca Rápida -->
      <div class="relative flex-grow">
        <span class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400 text-sm">
          🔍
        </span>
        <input type="text" id="filtro-busca" onkeyup="filtrarTabela()" placeholder="Buscar por descrição, categoria ou conta..." 
               class="w-full pl-9 pr-3 py-2 bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-slate-200 placeholder-slate-400 dark:placeholder-slate-500 focus:outline-none focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 transition">
      </div>

      <!-- Controle de Ordenação -->
      <div class="flex items-center gap-1 bg-slate-100 dark:bg-slate-800/80 p-1 rounded-xl border border-slate-200/80 dark:border-slate-700/60 shrink-0 self-start sm:self-auto" id="container-seletor-ordem">
        <span class="text-[11px] font-bold text-slate-500 dark:text-slate-400 pl-1.5 pr-0.5 hidden md:inline">Ordem:</span>
        <button type="button" 
                id="btn-ordem-crescente" 
                onclick="alterarOrdenacao('crescente')" 
                title="Data crescente: mais antigas primeiro"
                class="touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border {% if ordem_atual == 'crescente' %}bg-white dark:bg-slate-900 text-emerald-600 dark:text-emerald-400 border-slate-300/80 dark:border-slate-700 shadow-2xs{% else %}bg-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border-transparent{% endif %}">
          <span>⬆️ Data crescente</span>
        </button>
        <button type="button" 
                id="btn-ordem-decrescente" 
                onclick="alterarOrdenacao('decrescente')" 
                title="Data decrescente: mais recentes primeiro"
                class="touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border {% if ordem_atual == 'decrescente' %}bg-white dark:bg-slate-900 text-emerald-600 dark:text-emerald-400 border-slate-300/80 dark:border-slate-700 shadow-2xs{% else %}bg-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border-transparent{% endif %}">
          <span>⬇️ Data decrescente</span>
        </button>
      </div>
    </div>

    <!-- Botões de Filtro -->
    <div class="flex items-center gap-1.5 overflow-x-auto custom-scroll pb-1 sm:pb-0 shrink-0 border-t border-slate-100 dark:border-slate-800/60 pt-2">
      <button onclick="setFiltroTipo('todos')" id="btn-filtro-todos" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5">
        Todos
      </button>
      <button onclick="setFiltroTipo('despesa')" id="btn-filtro-despesa" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Despesas
      </button>
      <button onclick="setFiltroTipo('receita')" id="btn-filtro-receita" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Receitas
      </button>
      <button onclick="setFiltroStatus('pendente')" id="btn-filtro-pendente" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Pendentes
      </button>
      <button onclick="setFiltroStatus('pago')" id="btn-filtro-pago" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-transparent flex items-center gap-1.5">
        Pagas
      </button>
      <button onclick="setFiltroStatus('atrasadas')" id="btn-filtro-atrasadas" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-amber-600 dark:text-amber-400 hover:text-amber-500 border border-transparent flex items-center gap-1.5">
        <span>⚠️ Atrasadas</span>
        {% if qtd_atrasadas > 0 %}
        <span class="px-1.5 py-0.2 rounded-full text-[10px] font-black bg-rose-500 text-white">{{ qtd_atrasadas }}</span>
        {% endif %}
      </button>
      <button onclick="setFiltroPagaLeve()" id="btn-filtro-pagaleve" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-purple-600 dark:text-purple-400 hover:text-purple-500 border border-transparent flex items-center gap-1.5">
        <span>🛍️ Paga Leve</span>
      </button>
    </div>
  </div>'''

assert alvo_barra in html, "alvo_barra não encontrado"
html = html.replace(alvo_barra, subst_barra)
print("Barra de pesquisa e filtros atualizada com seletor de ordenação!")

# 4. Adicionar atributos data-data-iso, data-id e data-is-grupo nas linhas de tabela
# Linhas de grupo:
alvo_tr_grupo = '''          <!-- LINHA RESUMO AGRUPADA: {{ t.tipo_grupo | upper }} -->
          <tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group border-l-4 {% if t.tipo_grupo == 'cartao' %}border-l-indigo-500 bg-indigo-500/5 dark:bg-indigo-500/5{% else %}border-l-purple-500 bg-purple-500/5 dark:bg-purple-500/5{% endif %}" 
              data-tipo="despesa" 
              data-pago="{% if t.pago == 1 %}1{% elif t.situacao == 'parcial' %}parcial{% else %}0{% endif %}" 
              data-atrasada="{% if t.is_atrasada %}1{% else %}0{% endif %}"
              data-is-pagaleve="{% if t.tipo_grupo == 'pagaleve' %}1{% else %}0{% endif %}"
              data-mes-passado="0"
              data-grupo-id="{{ t.grupo_id }}"
              data-texto="{{ t.texto_busca }}"
              id="linha-grupo-{{ t.grupo_id }}">'
'''

# Vamos substituir via replace simples
alvo_tr_g_busca = 'id="linha-grupo-{{ t.grupo_id }}">'
subst_tr_g_busca = 'data-data-iso="{{ t.data }}"\n              data-id="0"\n              data-is-grupo="1"\n              id="linha-grupo-{{ t.grupo_id }}">'
html = html.replace(alvo_tr_g_busca, subst_tr_g_busca)

# Linha de detalhe do grupo:
alvo_tr_det = '<tr id="detalhes-{{ t.grupo_id }}" class="hidden bg-slate-50/80 dark:bg-slate-900/60 border-y border-dashed border-slate-200 dark:border-slate-800">'
subst_tr_det = '<tr id="detalhes-{{ t.grupo_id }}" data-parent-grupo="{{ t.grupo_id }}" class="hidden bg-slate-50/80 dark:bg-slate-900/60 border-y border-dashed border-slate-200 dark:border-slate-800">'
html = html.replace(alvo_tr_det, subst_tr_det)

# Linhas individuais normais:
alvo_tr_i_busca = 'id="linha-tr-{{ t.id }}">'
# Para a linha individual normal (não passada):
# Substituir data-mes-passado="0"
alvo_tr_ind_mes = 'data-mes-passado="0"\n              data-texto="{{ t.descricao | lower }}'
subst_tr_ind_mes = 'data-mes-passado="0"\n              data-data-iso="{{ t.data }}"\n              data-id="{{ t.id }}"\n              data-is-grupo="0"\n              data-texto="{{ t.descricao | lower }}'
html = html.replace(alvo_tr_ind_mes, subst_tr_ind_mes)

# Linhas de atrasadas passadas:
alvo_tr_pass_mes = 'data-mes-passado="1"\n              data-texto="{{ t.descricao | lower }}'
subst_tr_pass_mes = 'data-mes-passado="1"\n              data-data-iso="{{ t.data }}"\n              data-id="{{ t.id }}"\n              data-is-grupo="0"\n              data-texto="{{ t.descricao | lower }}'
html = html.replace(alvo_tr_pass_mes, subst_tr_pass_mes)

# 5. Adicionar funções JavaScript de ordenação e atualizar o DOMContentLoaded
bloco_js_ordem = '''  let ordemAtual = '{{ ordem_atual }}' || 'crescente';

  function navegarPeriodoComOrdem(periodo) {
    if (!periodo) return;
    window.location.href = `/lancamentos?periodo=${encodeURIComponent(periodo)}${ordemAtual ? '&ordem=' + encodeURIComponent(ordemAtual) : ''}`;
  }

  function atualizarBotoesOrdemUI(ordem) {
    const btnCrescente = document.getElementById('btn-ordem-crescente');
    const btnDecrescente = document.getElementById('btn-ordem-decrescente');
    
    const classeAtiva = 'bg-white dark:bg-slate-900 text-emerald-600 dark:text-emerald-400 border-slate-300/80 dark:border-slate-700 shadow-2xs';
    const classeInativa = 'bg-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border-transparent';

    if (ordem === 'crescente') {
      if (btnCrescente) {
        btnCrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeAtiva}`;
      }
      if (btnDecrescente) {
        btnDecrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeInativa}`;
      }
    } else {
      if (btnCrescente) {
        btnCrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeInativa}`;
      }
      if (btnDecrescente) {
        btnDecrescente.className = `touch-target px-2.5 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 cursor-pointer border ${classeAtiva}`;
      }
    }
  }

  function alterarOrdenacao(novaOrdem) {
    ordemAtual = (novaOrdem === 'decrescente') ? 'decrescente' : 'crescente';
    try {
      localStorage.setItem('oikos_ordem_lancamentos', ordemAtual);
    } catch (e) {}
    
    atualizarBotoesOrdemUI(ordemAtual);

    // Reordenar os elementos do DOM preservando agrupamentos
    reordenarTabelaDOM(ordemAtual);

    // Atualizar URL sem recarregar a tela preservando parâmetros existentes
    try {
      const url = new URL(window.location.href);
      url.searchParams.set('ordem', ordemAtual);
      window.history.replaceState({}, '', url.toString());
    } catch (e) {}

    // Preservar busca e filtros ativos
    filtrarTabela();
  }

  function reordenarTabelaDOM(ordem) {
    const tbody = document.querySelector('#tabela-transacoes tbody');
    if (!tbody) return;

    // Selecionar as linhas de transações do mês (data-mes-passado="0")
    const linhasMes = Array.from(tbody.querySelectorAll('tr.linha-transacao[data-mes-passado="0"]'));
    if (linhasMes.length === 0) return;

    // Criar blocos atômicos: cada linha principal emparelhada com sua respectiva linha de detalhe se houver
    const blocos = [];
    linhasMes.forEach(linha => {
      const grupoId = linha.getAttribute('data-grupo-id');
      let linhaFilha = null;
      if (grupoId) {
        linhaFilha = document.getElementById(`detalhes-${grupoId}`);
      }
      const dataIso = linha.getAttribute('data-data-iso') || '';
      const isGrupo = linha.getAttribute('data-is-grupo') === '1' ? 0 : 1;
      const idNum = parseInt(linha.getAttribute('data-id') || '0', 10);
      const texto = linha.getAttribute('data-texto') || '';

      blocos.push({
        linhaPrincipal: linha,
        linhaFilha: linhaFilha,
        dataIso: dataIso,
        isGrupo: isGrupo,
        idNum: idNum,
        texto: texto
      });
    });

    // Ordenar os blocos pela data completa ISO YYYY-MM-DD
    blocos.sort((a, b) => {
      if (a.dataIso !== b.dataIso) {
        if (ordem === 'crescente') {
          return a.dataIso.localeCompare(b.dataIso);
        } else {
          return b.dataIso.localeCompare(a.dataIso);
        }
      }
      // Desempate estável determinístico: grupos primeiro, depois por ID
      if (a.isGrupo !== b.isGrupo) {
        return a.isGrupo - b.isGrupo;
      }
      if (a.idNum !== b.idNum) {
        return (ordem === 'crescente') ? (a.idNum - b.idNum) : (b.idNum - a.idNum);
      }
      return a.texto.localeCompare(b.texto);
    });

    // Reanexar no tbody mantendo integridade perfeita dos pares pai/filho
    blocos.forEach(b => {
      tbody.appendChild(b.linhaPrincipal);
      if (b.linhaFilha) {
        tbody.appendChild(b.linhaFilha);
      }
    });
  }
'''

# Inserir o bloco JS antes de function toggleDetalhesGrupo
alvo_pos_js = "  function toggleDetalhesGrupo(grupoId) {"
assert alvo_pos_js in html, "alvo_pos_js não encontrado"
html = html.replace(alvo_pos_js, bloco_js_ordem + "\n" + alvo_pos_js)

# Atualizar o DOMContentLoaded para respeitar a preferência
alvo_dom = '''  document.addEventListener('DOMContentLoaded', () => {
    atualizarSubcategorias();
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('filtro') === 'atrasadas') {
      setFiltroStatus('atrasadas');
    } else {
      atualizarBotoesFiltro();
      filtrarTabela();
    }
  });'''

subst_dom = '''  document.addEventListener('DOMContentLoaded', () => {
    atualizarSubcategorias();
    
    // Inicialização da ordenação e preferência salva
    const urlParams = new URLSearchParams(window.location.search);
    const ordemUrl = urlParams.get('ordem');
    let ordemPreferida = 'crescente';
    try {
      ordemPreferida = localStorage.getItem('oikos_ordem_lancamentos') || 'crescente';
    } catch(e) {}

    if (!ordemUrl && ordemPreferida && ordemPreferida !== ordemAtual) {
      alterarOrdenacao(ordemPreferida);
    } else {
      if (ordemUrl) {
        ordemAtual = (ordemUrl === 'decrescente') ? 'decrescente' : 'crescente';
        try { localStorage.setItem('oikos_ordem_lancamentos', ordemAtual); } catch(e) {}
      }
      atualizarBotoesOrdemUI(ordemAtual);
    }

    if (urlParams.get('filtro') === 'atrasadas') {
      setFiltroStatus('atrasadas');
    } else {
      atualizarBotoesFiltro();
      filtrarTabela();
    }
  });'''

assert alvo_dom in html, "alvo_dom não encontrado"
html = html.replace(alvo_dom, subst_dom)

with open("templates/lancamentos.html", "w", encoding="utf-8") as f:
    f.write(html)

print("templates/lancamentos.html atualizado com sucesso!")
