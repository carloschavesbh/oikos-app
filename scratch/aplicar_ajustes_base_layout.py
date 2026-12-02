with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. SIDEBAR
pos_nav_start = text.find('<!-- 4 ROTINAS DIÁRIAS PRINCIPAIS -->')
if pos_nav_start == -1:
    pos_nav_start = text.find('<nav class="flex-1 py-4 px-2')

pos_nav_end = text.find('<!-- RODAPÉ DA SIDEBAR: PINO PARA FIXAR / RECOLHER -->')
sidebar_antiga = text[pos_nav_start:pos_nav_end]

sidebar_nova = '''<!-- 7 MÓDULOS OPERACIONAIS PRINCIPAIS -->
    <nav class="flex-1 py-4 px-2 space-y-1.5 overflow-y-auto custom-scroll" aria-label="Rotinas Diárias">
      
      <!-- 1. VISÃO GERAL -->
      <div class="sidebar-nav-item relative group">
        <a href="/" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'visao_geral' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M3.75 6A2.25 2.25 0 0 1 6 3.75h2.25A2.25 2.25 0 0 1 10.5 6v2.25a2.25 2.25 0 0 1-2.25 2.25H6a2.25 2.25 0 0 1-2.25-2.25V6ZM3.75 15.75A2.25 2.25 0 0 1 6 13.5h2.25a2.25 2.25 0 0 1 2.25 2.25V18a2.25 2.25 0 0 1-2.25 2.25H6A2.25 2.25 0 0 1 3.75 18v-2.25ZM13.5 6a2.25 2.25 0 0 1 2.25-2.25H18A2.25 2.25 0 0 1 20.25 6v2.25A2.25 2.25 0 0 1 18 10.5h-2.25a2.25 2.25 0 0 1-2.25-2.25V6ZM13.5 15.75a2.25 2.25 0 0 1 2.25-2.25H18a2.25 2.25 0 0 1 2.25 2.25V18A2.25 2.25 0 0 1 18 20.25h-2.25A2.25 2.25 0 0 1 13.5 18v-2.25Z"/></svg>
          <span class="sidebar-text truncate">Visão Geral</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Visão Geral
        </div>
      </div>

      <!-- 2. LANÇAMENTOS -->
      <div class="sidebar-nav-item relative group">
        <a href="/lancamentos" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'lancamentos' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M8.25 6.75h12M8.25 12h12m-12 5.25h12M3.75 6.75h.007v.008H3.75V6.75Zm.375 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0ZM3.75 12h.007v.008H3.75V12Zm.375 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm-.375 5.25h.007v.008H3.75v-.008Zm.375 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Z"/></svg>
          <span class="sidebar-text truncate">Lançamentos</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Lançamentos
        </div>
      </div>

      <!-- 3. MEUS CARTÕES -->
      <div class="sidebar-nav-item relative group">
        <a href="/cartoes" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'cartoes' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M2.25 8.25h19.5M2.25 9h19.5m-16.5 5.25h6m-6 2.25h3m-6.75 4.5h18a2.25 2.25 0 0 0 2.25-2.25V6.75A2.25 2.25 0 0 0 19.5 4.5h-18A2.25 2.25 0 0 0 0 6.75v10.5A2.25 2.25 0 0 0 2.25 19.5Z"/></svg>
          <span class="sidebar-text truncate">Meus Cartões</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Meus Cartões
        </div>
      </div>

      <!-- 4. PAGA LEVE -->
      <div class="sidebar-nav-item relative group">
        <a href="/pagaleve" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'pagaleve' %}bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="m3.75 13.5 10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75Z"/></svg>
          <span class="sidebar-text truncate">Paga Leve</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Paga Leve
        </div>
      </div>

      <!-- 5. OIKOS DRIVE -->
      <div class="sidebar-nav-item relative group">
        <a href="/drive" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab in ['motorista', 'drive'] %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M8.25 18.75a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h6m-9 0H3.375a1.125 1.125 0 0 1-1.125-1.125V14.25m17.25 4.5a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h1.125c.621 0 1.129-.504 1.09-1.124a17.902 17.902 0 0 0-3.213-9.193 2.056 2.056 0 0 0-1.58-.86H14.25M16.5 18.75h-2.25m0-11.25V3.75m0 3.75h-7.5M3.75 14.25 5.25 9.75a1.5 1.5 0 0 1 1.423-1.023h7.577"/></svg>
          <span class="sidebar-text truncate">Oikos Drive</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Oikos Drive
        </div>
      </div>

      <!-- 6. PLANEJAMENTO -->
      <div class="sidebar-nav-item relative group">
        <a href="/planejamento" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'planejamento' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M15.042 21.672 13.684 16.6m0 0-2.51 2.225.569-9.47 5.227 7.917-3.286-.672ZM12 2.25V4.5m5.834.166-1.591 1.591M20.25 10.5H18M7.757 14.743l-1.59 1.59M6 10.5H3.75m4.007-4.243-1.59-1.59"/></svg>
          <span class="sidebar-text truncate">Planejamento</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Planejamento
        </div>
      </div>

      <!-- 7. RELATÓRIOS -->
      <div class="sidebar-nav-item relative group">
        <a href="/relatorios" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'relatorios' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-2xs font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75ZM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625ZM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z"/></svg>
          <span class="sidebar-text truncate">Relatórios</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Relatórios
        </div>
      </div>

    </nav>

    '''

# 2. DROPDOWN PERFIL
target_dropdown = '''          <a href="/simulador" class="flex items-center gap-2.5 px-4 py-2 hover:bg-slate-50 dark:hover:bg-slate-800/80 transition">
            <span>🎯</span> <span>Simulador de Cenários</span>
          </a>'''

replacement_dropdown = '''          <a href="/simulador" class="flex items-center gap-2.5 px-4 py-2 hover:bg-slate-50 dark:hover:bg-slate-800/80 transition">
            <span>🎯</span> <span>Simulador de Cenários</span>
          </a>
          <a href="/categorias" class="flex items-center gap-2.5 px-4 py-2 hover:bg-slate-50 dark:hover:bg-slate-800/80 transition text-emerald-600 dark:text-emerald-400 font-bold">
            <span>🏷️</span> <span>Gerenciar Categorias</span>
          </a>'''

# 3. HTML MODAL DESPESA/RECEITA CATEGORIA + SUBCATEGORIA
target_modal_cat = '''          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Categoria*</label>
              <select id="global-select-categoria" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                <!-- Populado dinamicamente -->
              </select>
            </div>
            <div id="global-wrap-conta-unica">'''

replacement_modal_cat = '''          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Categoria Principal*</label>
              <select id="global-select-categoria" onchange="aoMudarCategoriaGlobal()" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm font-semibold focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                <!-- Populado dinamicamente com Categorias Pais -->
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Subcategoria (Opcional)</label>
              <select id="global-select-subcategoria" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                <option value="">(Nenhuma / Geral)</option>
              </select>
            </div>
          </div>
          <div class="grid grid-cols-1 gap-3">
            <div id="global-wrap-conta-unica">'''

# 4. HTML ABA CARTÃO SUBCATEGORIA
target_cartao_subcat = '''            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Categoria *</label>
              <select id="global-cartao-categoria"
                      class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-orange-500 focus:outline-none">
                <!-- Populado dinamicamente -->
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Subcategoria</label>
              <input type="text" id="global-cartao-subcategoria" placeholder="Opcional"
                     class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-orange-500 focus:outline-none">
            </div>'''

replacement_cartao_subcat = '''            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Categoria *</label>
              <select id="global-cartao-categoria" onchange="aoMudarCategoriaCartaoGlobal()"
                      class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-orange-500 focus:outline-none">
                <!-- Populado dinamicamente -->
              </select>
            </div>
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Subcategoria</label>
              <select id="global-cartao-subcategoria"
                      class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-orange-500 focus:outline-none">
                <option value="">(Nenhuma / Geral)</option>
              </select>
            </div>'''

# 5. JS CATEGORIA POP
target_js_cat_pop = '''      const selCat = document.getElementById('global-select-categoria');
      if (cacheOpcoesGlobal && selCat) {
        if (tipo === 'receita') {
          selCat.innerHTML = cacheOpcoesGlobal.categorias_receita.map(c => `<option value="${c}">${c}</option>`).join('');
        } else {
          selCat.innerHTML = cacheOpcoesGlobal.categorias_despesa.map(c => `<option value="${c}">${c}</option>`).join('');
        }
      }'''

replacement_js_cat_pop = '''      const selCat = document.getElementById('global-select-categoria');
      if (cacheOpcoesGlobal && selCat) {
        if (tipo === 'receita') {
          selCat.innerHTML = cacheOpcoesGlobal.categorias_receita.map(c => `<option value="${c}">${c}</option>`).join('');
        } else {
          selCat.innerHTML = cacheOpcoesGlobal.categorias_despesa.map(c => `<option value="${c}">${c}</option>`).join('');
        }
        aoMudarCategoriaGlobal();
      }'''

# 6. POPULAR ABA CARTÃO
target_popular_cartao = '''      if (selCat && dados.categorias_despesa) {
        selCat.innerHTML = dados.categorias_despesa.map(cat => {
          return `<option value="${cat}">${cat}</option>`;
        }).join('');
      }'''

replacement_popular_cartao = '''      if (selCat && dados.categorias_despesa) {
        selCat.innerHTML = dados.categorias_despesa.map(cat => {
          return `<option value="${cat}">${cat}</option>`;
        }).join('');
        aoMudarCategoriaCartaoGlobal();
      }'''

# 7. FUNÇÕES AUXILIARES DE SUBCATEGORIA
target_funcs_cartao = '''    function formatarTextoOpcaoConta(c) {'''

replacement_funcs_cartao = '''    function aoMudarCategoriaGlobal(subcatSelecionada = '') {
      const selCat = document.getElementById('global-select-categoria');
      const selSub = document.getElementById('global-select-subcategoria');
      if (!selCat || !selSub) return;
      const cat = selCat.value;
      const mapa = (cacheOpcoesGlobal && cacheOpcoesGlobal.mapa_subcategorias) ? cacheOpcoesGlobal.mapa_subcategorias : {};
      const subs = mapa[cat] || [];

      selSub.innerHTML = '<option value="">(Nenhuma / Geral)</option>';
      subs.forEach(s => {
        const opt = document.createElement('option');
        opt.value = s;
        opt.textContent = s;
        if (subcatSelecionada && s.toLowerCase() === subcatSelecionada.toLowerCase()) {
          opt.selected = true;
        }
        selSub.appendChild(opt);
      });
    }

    function aoMudarCategoriaCartaoGlobal(subcatSelecionada = '') {
      const selCat = document.getElementById('global-cartao-categoria');
      const selSub = document.getElementById('global-cartao-subcategoria');
      if (!selCat || !selSub) return;
      const cat = selCat.value;
      const mapa = (cacheOpcoesGlobal && cacheOpcoesGlobal.mapa_subcategorias) ? cacheOpcoesGlobal.mapa_subcategorias : {};
      const subs = mapa[cat] || [];

      selSub.innerHTML = '<option value="">(Nenhuma / Geral)</option>';
      subs.forEach(s => {
        const opt = document.createElement('option');
        opt.value = s;
        opt.textContent = s;
        if (subcatSelecionada && s.toLowerCase() === subcatSelecionada.toLowerCase()) {
          opt.selected = true;
        }
        selSub.appendChild(opt);
      });
    }

    function formatarTextoOpcaoConta(c) {'''

# 8. SUBMETER NORMAL
target_submit_normal = '''          // Despesa ou Receita normal
          const cat = document.getElementById('global-select-categoria').value;
          const conta = document.getElementById('global-select-conta').value;
          const pago = document.getElementById('global-check-pago').checked ? 1 : 0;
          const chkSplit = document.getElementById('global-check-split');

          const fd = new FormData();
          fd.append('data', data);
          fd.append('tipo', tipo);
          fd.append('valor', valor);
          fd.append('descricao', desc);
          fd.append('categoria', cat);
          fd.append('pago', pago);'''

replacement_submit_normal = '''          // Despesa ou Receita normal
          const cat = document.getElementById('global-select-categoria').value;
          const subcat = document.getElementById('global-select-subcategoria')?.value || '';
          const conta = document.getElementById('global-select-conta').value;
          const pago = document.getElementById('global-check-pago').checked ? 1 : 0;
          const chkSplit = document.getElementById('global-check-split');

          const fd = new FormData();
          fd.append('data', data);
          fd.append('tipo', tipo);
          fd.append('valor', valor);
          fd.append('descricao', desc);
          fd.append('categoria', cat);
          fd.append('subcategoria', subcat);
          fd.append('pago', pago);'''

print("Sidebar check:", sidebar_antiga in text)
print("Dropdown check:", target_dropdown in text)
print("Modal Cat check:", target_modal_cat in text)
print("Cartao Subcat check:", target_cartao_subcat in text)
print("JS Cat Pop check:", target_js_cat_pop in text)
print("Popular Cartao check:", target_popular_cartao in text)
print("Funcs Cartao check:", target_funcs_cartao in text)
print("Submit Normal check:", target_submit_normal in text)

if all([
    sidebar_antiga in text,
    target_dropdown in text,
    target_modal_cat in text,
    target_cartao_subcat in text,
    target_js_cat_pop in text,
    target_popular_cartao in text,
    target_funcs_cartao in text,
    target_submit_normal in text
]):
    new_text = text.replace(sidebar_antiga, sidebar_nova, 1)
    new_text = new_text.replace(target_dropdown, replacement_dropdown, 1)
    new_text = new_text.replace(target_modal_cat, replacement_modal_cat, 1)
    new_text = new_text.replace(target_cartao_subcat, replacement_cartao_subcat, 1)
    new_text = new_text.replace(target_js_cat_pop, replacement_js_cat_pop, 1)
    new_text = new_text.replace(target_popular_cartao, replacement_popular_cartao, 1)
    new_text = new_text.replace(target_funcs_cartao, replacement_funcs_cartao, 1)
    new_text = new_text.replace(target_submit_normal, replacement_submit_normal, 1)

    with open('templates/base.html', 'w', encoding='utf-8') as f:
        f.write(new_text)
    print("templates/base.html atualizado com sucesso!")
else:
    print("Erro: algum target nao foi encontrado!")
