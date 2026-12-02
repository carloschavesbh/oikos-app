# -*- coding: utf-8 -*-

with open("templates/lancamentos.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Adicionar botão de filtro Paga Leve na barra de filtros
alvo_filtro = """      <button onclick="setFiltroStatus('atrasadas')" id="btn-filtro-atrasadas" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-amber-600 dark:text-amber-400 hover:text-amber-500 border border-transparent flex items-center gap-1.5">
        <span>⚠️ Atrasadas</span>
        {% if qtd_atrasadas > 0 %}
        <span class="px-1.5 py-0.2 rounded-full text-[10px] font-black bg-rose-500 text-white">{{ qtd_atrasadas }}</span>
        {% endif %}
      </button>"""

subst_filtro = alvo_filtro + """
      <button onclick="setFiltroPagaLeve()" id="btn-filtro-pagaleve" class="btn-filtro px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 dark:bg-slate-800/60 text-purple-600 dark:text-purple-400 hover:text-purple-500 border border-transparent flex items-center gap-1.5">
        <span>🛍️ Paga Leve</span>
      </button>"""

if alvo_filtro in content:
    content = content.replace(alvo_filtro, subst_filtro, 1)

# 2. Atualizar linha de transações do mês (data-is-pagaleve e data-texto)
alvo_tr = """          <tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group" 
              data-tipo="{{ t.tipo }}" 
              data-pago="{{ t.pago }}" 
              data-atrasada="{% if t.is_atrasada %}1{% else %}0{% endif %}"
              data-mes-passado="0"
              data-texto="{{ t.descricao | lower }} {{ t.categoria | lower }} {{ (t.subcategoria or '') | lower }} {{ t.conta | lower }}"
              id="linha-tr-{{ t.id }}">"""

subst_tr = """          <tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group" 
              data-tipo="{{ t.tipo }}" 
              data-pago="{{ t.pago }}" 
              data-atrasada="{% if t.is_atrasada %}1{% else %}0{% endif %}"
              data-is-pagaleve="{% if t.is_pagaleve %}1{% else %}0{% endif %}"
              data-mes-passado="0"
              data-texto="{{ t.descricao | lower }} {{ t.categoria | lower }} {{ (t.subcategoria or '') | lower }} {{ t.conta | lower }} {{ (t.titular or '') | lower }} {% if t.is_pagaleve %}pagaleve paga leve parcela {{ t.numero_parcela }}/{{ t.total_parcelas_compra }}{% endif %}"
              id="linha-tr-{{ t.id }}">"""

if alvo_tr in content:
    content = content.replace(alvo_tr, subst_tr, 1)

# 3. Atualizar linha de transações atrasadas
alvo_tr_atrasada = """          <tr class="linha-transacao linha-transacao-passada bg-amber-500/5 hover:bg-amber-500/15 transition group border-l-2 border-l-rose-500" 
              data-tipo="{{ t.tipo }}" 
              data-pago="0" 
              data-atrasada="1"
              data-mes-passado="1"
              data-texto="{{ t.descricao | lower }} {{ t.categoria | lower }} {{ t.conta | lower }}"
              id="linha-tr-{{ t.id }}"
              style="display: none;">"""

subst_tr_atrasada = """          <tr class="linha-transacao linha-transacao-passada bg-amber-500/5 hover:bg-amber-500/15 transition group border-l-2 border-l-rose-500" 
              data-tipo="{{ t.tipo }}" 
              data-pago="0" 
              data-atrasada="1"
              data-is-pagaleve="{% if t.is_pagaleve %}1{% else %}0{% endif %}"
              data-mes-passado="1"
              data-texto="{{ t.descricao | lower }} {{ t.categoria | lower }} {{ (t.subcategoria or '') | lower }} {{ t.conta | lower }} {{ (t.titular or '') | lower }} {% if t.is_pagaleve %}pagaleve paga leve parcela {{ t.numero_parcela }}/{{ t.total_parcelas_compra }}{% endif %}"
              id="linha-tr-{{ t.id }}"
              style="display: none;">"""

assert alvo_tr_atrasada in content, "Alvo TR atrasada não encontrado!"
content = content.replace(alvo_tr_atrasada, subst_tr_atrasada, 1)

# 4. Badge do Paga Leve na descrição da tabela do mês
alvo_badge_desc = """                  {% if t.grupo_parcelamento %}
                    {% if 'fixa' in t.grupo_parcelamento or 'recorren' in t.grupo_parcelamento %}
                    <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-blue-500/10 text-blue-600 dark:text-blue-400 border border-blue-500/20">
                      Recorrente
                    </span>
                    {% else %}
                    <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-purple-500/10 text-purple-600 dark:text-purple-400 border border-purple-500/20">
                      Parcelado ({{ t.grupo_parcelamento }})
                    </span>
                    {% endif %}
                  {% endif %}"""

subst_badge_desc = """                  {% if t.is_pagaleve %}
                  <div class="mt-1 flex flex-wrap items-center gap-1.5">
                    <a href="{{ t.pagaleve_link }}" class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-purple-500/15 text-purple-600 dark:text-purple-300 border border-purple-500/30 hover:bg-purple-500/25 transition" title="Ver compra original no Paga Leve">
                      <span>🛍️ Paga Leve</span>
                      <span>•</span>
                      <span>Parcela {{ t.numero_parcela }}/{{ t.total_parcelas_compra }}</span>
                      <span>•</span>
                      <span>👤 {{ t.titular }}</span>
                      <span class="text-[9px] opacity-75">➔</span>
                    </a>
                  </div>
                  {% elif t.grupo_parcelamento %}
                    {% if 'fixa' in t.grupo_parcelamento or 'recorren' in t.grupo_parcelamento %}
                    <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-blue-500/10 text-blue-600 dark:text-blue-400 border border-blue-500/20">
                      Recorrente
                    </span>
                    {% else %}
                    <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-purple-500/10 text-purple-600 dark:text-purple-400 border border-purple-500/20">
                      Parcelado ({{ t.grupo_parcelamento }})
                    </span>
                    {% endif %}
                  {% endif %}"""

if alvo_badge_desc in content:
    content = content.replace(alvo_badge_desc, subst_badge_desc, 1)

# 5. Badge do Paga Leve nas atrasadas
alvo_badge_atrasada = """                  <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                    Mês Anterior
                  </span>"""

subst_badge_atrasada = """                  <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                    Mês Anterior
                  </span>
                  {% if t.is_pagaleve %}
                  <div class="mt-1 flex flex-wrap items-center gap-1.5">
                    <a href="{{ t.pagaleve_link }}" class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-purple-500/15 text-purple-600 dark:text-purple-300 border border-purple-500/30 hover:bg-purple-500/25 transition" title="Ver compra original no Paga Leve">
                      <span>🛍️ Paga Leve</span>
                      <span>•</span>
                      <span>Parcela {{ t.numero_parcela }}/{{ t.total_parcelas_compra }}</span>
                      <span>•</span>
                      <span>👤 {{ t.titular }}</span>
                      <span class="text-[9px] opacity-75">➔</span>
                    </a>
                  </div>
                  {% endif %}"""

if alvo_badge_atrasada in content:
    content = content.replace(alvo_badge_atrasada, subst_badge_atrasada, 1)

# 6. Atalho Paga Leve no Modal de Novo Lançamento (logo após seleção de tipo)
alvo_modal_tipo = """        <div class="grid grid-cols-2 gap-2">
          <label class="flex items-center justify-center gap-2 p-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 cursor-pointer hover:border-rose-500/50 has-[:checked]:border-rose-500 has-[:checked]:bg-rose-500/10 transition">
            <input type="radio" name="tipo" id="radio-tipo-despesa" value="despesa" checked class="accent-rose-500" onchange="atualizarEstiloTipo()">
            <span class="text-xs font-bold text-rose-500 dark:text-rose-400">📉 Despesa</span>
          </label>
          <label class="flex items-center justify-center gap-2 p-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 cursor-pointer hover:border-emerald-500/50 has-[:checked]:border-emerald-500 has-[:checked]:bg-emerald-500/10 transition">
            <input type="radio" name="tipo" id="radio-tipo-receita" value="receita" class="accent-emerald-500" onchange="atualizarEstiloTipo()">
            <span class="text-xs font-bold text-emerald-600 dark:text-emerald-400">📈 Receita</span>
          </label>
        </div>
      </div>"""

subst_modal_tipo = alvo_modal_tipo + """

      <!-- Atalho Amigável Paga Leve (Pix 4x) -->
      <div class="p-2.5 rounded-xl bg-purple-500/10 border border-purple-500/25 flex items-center justify-between text-xs">
        <div class="flex items-center gap-2">
          <span class="text-base">🛍️</span>
          <span class="text-purple-700 dark:text-purple-300 font-semibold text-[11px] sm:text-xs">Compra no Paga Leve (Pix 4x)?</span>
        </div>
        <a href="/pagaleve" class="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-purple-600 hover:bg-purple-500 text-white font-bold text-[11px] shadow-sm transition">
          Cadastrar no Paga Leve ➔
        </a>
      </div>"""

if alvo_modal_tipo in content:
    content = content.replace(alvo_modal_tipo, subst_modal_tipo, 1)

# 7. Categorias e subcategorias com opção de criação imediata sem catálogo paralelo
alvo_cat_sub = """      <!-- Categorias e subcategorias -->
      <div class="grid grid-cols-2 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Categoria</label>
          <select name="categoria" id="input-categoria" required onchange="atualizarSubcategorias()"
                  class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
            <option value="Alimentação">🛒 Alimentação</option>
            <option value="Transporte">🚗 Transporte</option>
            <option value="Combustível">⛽ Combustível</option>
            <option value="Moradia/Contas">🏠 Moradia/Contas</option>
            <option value="Saúde">💊 Saúde</option>
            <option value="Pessoal">👤 Pessoal</option>
            <option value="Transferência">🔄 Transferência</option>
            <option value="99 Produção">🚕 99 Produção</option>
            <option value="Salário">💼 Salário / Renda</option>
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Subcategoria</label>
          <select name="subcategoria" id="subcategoria"
                  class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
            <!-- Preenchido via JS por atualizarSubcategorias() -->
          </select>
        </div>
      </div>"""

subst_cat_sub = """      <!-- Categorias e subcategorias -->
      <div class="grid grid-cols-2 gap-2.5">
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Categoria</label>
            <button type="button" onclick="alternarNovaCategoriaLancamento()" id="btn-toggle-nova-cat" class="text-[10px] text-emerald-600 dark:text-emerald-400 hover:underline font-semibold cursor-pointer">
              + Nova
            </button>
          </div>
          <select name="categoria" id="input-categoria" required onchange="atualizarSubcategorias()"
                  class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
            <option value="Alimentação">🛒 Alimentação</option>
            <option value="Transporte">🚗 Transporte</option>
            <option value="Combustível">⛽ Combustível</option>
            <option value="Moradia/Contas">🏠 Moradia/Contas</option>
            <option value="Saúde">💊 Saúde</option>
            <option value="Pessoal">👤 Pessoal</option>
            <option value="Transferência">🔄 Transferência</option>
            <option value="99 Produção">🚕 99 Produção</option>
            <option value="Salário">💼 Salário / Renda</option>
            <option value="Sem categoria">🏷️ Sem categoria</option>
          </select>
          <input type="text" id="input-categoria-custom" placeholder="Nova categoria..."
                 class="hidden w-full mt-1.5 px-3 py-1.5 bg-slate-50 dark:bg-slate-950 border border-emerald-500 rounded-xl text-xs text-slate-900 dark:text-white focus:outline-none">
        </div>
        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">Subcategoria</label>
            <button type="button" onclick="alternarNovaSubcategoriaLancamento()" id="btn-toggle-nova-subcat" class="text-[10px] text-emerald-600 dark:text-emerald-400 hover:underline font-semibold cursor-pointer">
              + Nova
            </button>
          </div>
          <select name="subcategoria" id="subcategoria"
                  class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
            <!-- Preenchido via JS por atualizarSubcategorias() -->
          </select>
          <input type="text" id="input-subcategoria-custom" placeholder="Nova subcategoria..."
                 class="hidden w-full mt-1.5 px-3 py-1.5 bg-slate-50 dark:bg-slate-950 border border-emerald-500 rounded-xl text-xs text-slate-900 dark:text-white focus:outline-none">
        </div>
      </div>"""

if alvo_cat_sub in content:
    content = content.replace(alvo_cat_sub, subst_cat_sub, 1)

# 8. Atualizar funções JavaScript (filtro Paga Leve e alternância de nova categoria)
alvo_js_filtro = """  function setFiltroStatus(status) {
    filtroStatusAtual = status;
    filtroTipoAtual = 'todos';
    atualizarBotoesFiltro();
    filtrarTabela();
  }"""

subst_js_filtro = """  function setFiltroStatus(status) {
    filtroStatusAtual = status;
    filtroTipoAtual = 'todos';
    atualizarBotoesFiltro();
    filtrarTabela();
  }

  function setFiltroPagaLeve() {
    filtroStatusAtual = 'pagaleve';
    filtroTipoAtual = 'todos';
    atualizarBotoesFiltro();
    filtrarTabela();
  }

  function alternarNovaCategoriaLancamento() {
    const sel = document.getElementById('input-categoria');
    const inp = document.getElementById('input-categoria-custom');
    const btn = document.getElementById('btn-toggle-nova-cat');
    if (inp.classList.contains('hidden')) {
      inp.classList.remove('hidden');
      inp.focus();
      btn.textContent = '✕ Lista';
    } else {
      inp.classList.add('hidden');
      inp.value = '';
      btn.textContent = '+ Nova';
    }
  }

  function alternarNovaSubcategoriaLancamento() {
    const sel = document.getElementById('subcategoria');
    const inp = document.getElementById('input-subcategoria-custom');
    const btn = document.getElementById('btn-toggle-nova-subcat');
    if (inp.classList.contains('hidden')) {
      inp.classList.remove('hidden');
      inp.focus();
      btn.textContent = '✕ Lista';
    } else {
      inp.classList.add('hidden');
      inp.value = '';
      btn.textContent = '+ Nova';
    }
  }"""

if alvo_js_filtro in content:
    content = content.replace(alvo_js_filtro, subst_js_filtro, 1)

# 9. Atualizar atualizarBotoesFiltro para destacar botão Paga Leve
alvo_btn_estilo = """    } else if (filtroStatusAtual === 'atrasadas') {
      const b = document.getElementById('btn-filtro-atrasadas');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-bold bg-amber-500/25 text-amber-600 dark:text-amber-300 border border-amber-500/40 shadow-sm flex items-center gap-1.5';"""

subst_btn_estilo = """    } else if (filtroStatusAtual === 'pagaleve') {
      const b = document.getElementById('btn-filtro-pagaleve');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-bold bg-purple-500/25 text-purple-600 dark:text-purple-300 border border-purple-500/40 shadow-sm flex items-center gap-1.5';
    } else if (filtroStatusAtual === 'atrasadas') {
      const b = document.getElementById('btn-filtro-atrasadas');
      if (b) b.className = 'btn-filtro px-3 py-1.5 rounded-xl text-xs font-bold bg-amber-500/25 text-amber-600 dark:text-amber-300 border border-amber-500/40 shadow-sm flex items-center gap-1.5';"""

if alvo_btn_estilo in content:
    content = content.replace(alvo_btn_estilo, subst_btn_estilo, 1)

# 10. Atualizar lógica de filtrarTabela para aplicar filtro Paga Leve
alvo_filtra_linha = """      if (filtroStatusAtual === 'atrasadas') {
        atendeFiltro = ehAtrasada;
      } else {"""

subst_filtra_linha = """      if (filtroStatusAtual === 'atrasadas') {
        atendeFiltro = ehAtrasada;
      } else if (filtroStatusAtual === 'pagaleve') {
        const isPl = linha.getAttribute('data-is-pagaleve') === '1';
        atendeFiltro = isPl;
      } else {"""

if alvo_filtra_linha in content:
    content = content.replace(alvo_filtra_linha, subst_filtra_linha, 1)

# 11. Ajustar salvarLancamento para considerar categoria custom se digitada
alvo_salvar_tr = """    const formData = new FormData(form);
    
    // Converte os valores monetários mascarados para float puro antes de enviar"""

subst_salvar_tr = """    const formData = new FormData(form);

    const catCustom = document.getElementById('input-categoria-custom');
    if (catCustom && !catCustom.classList.contains('hidden') && catCustom.value.trim()) {
      formData.set('categoria', catCustom.value.trim());
    }
    const subCustom = document.getElementById('input-subcategoria-custom');
    if (subCustom && !subCustom.classList.contains('hidden') && subCustom.value.trim()) {
      formData.set('subcategoria', subCustom.value.trim());
    }
    
    // Converte os valores monetários mascarados para float puro antes de enviar"""

if alvo_salvar_tr in content:
    content = content.replace(alvo_salvar_tr, subst_salvar_tr, 1)

with open("templates/lancamentos.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Ajustes em templates/lancamentos.html aplicados com sucesso!")
