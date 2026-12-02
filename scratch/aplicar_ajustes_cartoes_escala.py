import re

path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Harmonização do Card "Gastos por Categoria"
# Substituir cabeçalho
cat_header_old = """        <div class="flex items-center justify-between gap-1 pb-1 border-b border-slate-100 dark:border-slate-800/80">
          <h2 class="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
            <span>🍩</span> Gastos por Categoria
          </h2>
          <span class="text-[10px] font-extrabold text-slate-700 dark:text-slate-300">
            {{ crd.total_fatura | moeda }}
          </span>
        </div>"""

cat_header_new = """        <div class="flex items-center justify-between gap-1 pb-1 border-b border-slate-100 dark:border-slate-800/80">
          <h2 class="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
            <span>🍩</span> Gastos por Categoria
          </h2>
          <span class="text-xs font-semibold text-slate-700 dark:text-slate-300">
            {{ crd.total_fatura | moeda }}
          </span>
        </div>"""

assert cat_header_old in content, "cat_header_old nao encontrado!"
content = content.replace(cat_header_old, cat_header_new, 1)

# Substituir lista de categorias
cat_list_old = """            {% for f in crd.categorias_fatura[:4] %}
            <div class="flex items-center justify-between text-[11px] leading-tight gap-1">
              <div class="flex items-center gap-1.5 min-w-0 truncate">
                <span class="w-2 h-2 rounded-full shrink-0" style="background-color: {{ f.cor }};"></span>
                <span class="text-slate-700 dark:text-slate-300 font-medium truncate" title="{{ f.categoria }}">{{ f.categoria }}</span>
              </div>
              <span class="text-slate-900 dark:text-white font-bold shrink-0 text-[10px]">
                {{ f.pct }}%
              </span>
            </div>
            {% endfor %}"""

cat_list_new = """            {% for f in crd.categorias_fatura[:4] %}
            <div class="flex items-center justify-between gap-1 leading-tight">
              <div class="flex items-center gap-1.5 min-w-0 truncate">
                <span class="w-2 h-2 rounded-full shrink-0" style="background-color: {{ f.cor }};"></span>
                <span class="text-xs text-slate-700 dark:text-slate-300 font-medium truncate" title="{{ f.categoria }}">{{ f.categoria }}</span>
              </div>
              <span class="text-xs font-semibold text-slate-500 dark:text-slate-400 shrink-0">
                {{ f.pct }}%
              </span>
            </div>
            {% endfor %}"""

assert cat_list_old in content, "cat_list_old nao encontrado!"
content = content.replace(cat_list_old, cat_list_new, 1)

# 2. Escala do Botão Pagar Fatura
btn_pagar_old = """          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="h-9 px-3.5 py-1.5 text-sm font-semibold rounded-lg bg-emerald-600 hover:bg-emerald-500 shadow-sm transition inline-flex items-center gap-1.5 cursor-pointer text-white active:scale-95">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>"""

btn_pagar_new = """          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="h-8 px-3 text-xs font-semibold rounded-md bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition inline-flex items-center gap-1 cursor-pointer active:scale-95">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>"""

assert btn_pagar_old in content, "btn_pagar_old nao encontrado!"
content = content.replace(btn_pagar_old, btn_pagar_new, 1)

# 3. Tabela de Compras: onclick da linha tr e do botão "⋯"
tr_old = """              <tr class="hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition cursor-pointer"
                  onclick="abrirDrawerEditarCompraDoItem({{ item | tojson }})"
                  title="Clique para ver detalhes e editar esta compra">"""

tr_new = """              <tr class="hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition cursor-pointer"
                  onclick="abrirEdicaoCompraCartao({{ item.id }})"
                  title="Clique para ver detalhes e editar esta compra">"""

assert tr_old in content, "tr_old nao encontrado!"
content = content.replace(tr_old, tr_new, 1)

# Coluna PARCELA
parc_old = """                <td class="py-2.5 px-3 text-center whitespace-nowrap">
                  {% if item.is_fixo or (item.grupo_parcelamento and 'fixa' in item.grupo_parcelamento) or ('wellhub' in item.descricao.lower()) %}
                    <span class="text-xs px-2 py-0.5 rounded-full bg-slate-700/50 text-slate-300 font-medium">Fixo</span>
                  {% elif item.numero_parcela and item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                      {{ item.numero_parcela }}/{{ item.total_parcelas_compra }}
                    </span>
                  {% elif item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                      {{ item.total_parcelas_compra }}x
                    </span>
                  {% else %}
                    <span class="text-[11px] text-slate-400 dark:text-slate-500 font-medium">À vista</span>
                  {% endif %}
                </td>"""

parc_new = """                <td class="py-2.5 px-3 text-center whitespace-nowrap">
                  {% if item.is_fixo or (item.grupo_parcelamento and 'fixa' in item.grupo_parcelamento) or ('wellhub' in item.descricao.lower()) %}
                    <span class="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700/60" title="Despesa Recorrente Fixa"><svg class="w-3 h-3 text-slate-400" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/></svg> Fixo</span>
                  {% elif item.numero_parcela and item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                      {{ item.numero_parcela }}/{{ item.total_parcelas_compra }}
                    </span>
                  {% elif item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                      {{ item.total_parcelas_compra }}x
                    </span>
                  {% else %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-medium bg-slate-100/60 dark:bg-slate-800/60 text-slate-500 dark:text-slate-400 border border-slate-200/80 dark:border-slate-700/50">À vista</span>
                  {% endif %}
                </td>"""

assert parc_old in content, "parc_old nao encontrado!"
content = content.replace(parc_old, parc_new, 1)

# Dropdown botão Editar Compra
menu_btn_old = """                      <button type="button"
                              onclick='event.stopPropagation(); abrirDrawerEditarCompraDoItem({{ item | tojson }})'
                              class="w-full flex items-center gap-2 px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 transition text-left cursor-pointer">
                        <span>✏️</span> Editar Compra
                      </button>"""

menu_btn_new = """                      <button type="button"
                              onclick="event.stopPropagation(); abrirEdicaoCompraCartao({{ item.id }})"
                              class="w-full flex items-center gap-2 px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 transition text-left cursor-pointer">
                        <span>✏️</span> Editar Compra
                      </button>"""

assert menu_btn_old in content, "menu_btn_old nao encontrado!"
content = content.replace(menu_btn_old, menu_btn_new, 1)

# 4. JS: Mapa de compras e função abrirEdicaoCompraCartao(id)
js_drawer_target = """  // ==========================================
  // DRAWER LATERAL DE EDIÇÃO DA COMPRA
  // ==========================================
  let itemCompraAtivoDrawer = null;"""

js_drawer_new = """  // ==========================================
  // DRAWER LATERAL DE EDIÇÃO DA COMPRA
  // ==========================================
  let itemCompraAtivoDrawer = null;

  // Mapa global de compras da fatura para abertura segura sem conflito de aspas
  const COMPRAS_FATURA_MAP = {
    {% for item in crd.compras %}
    "{{ item.id }}": {{ item | tojson }},
    {% endfor %}
  };

  async function abrirEdicaoCompraCartao(id) {
    if (!id) return;
    let item = COMPRAS_FATURA_MAP[String(id)] || COMPRAS_FATURA_MAP[Number(id)];
    if (!item) {
      try {
        const resp = await fetch(`/api/transacoes/${id}`);
        if (resp.ok) {
          item = await resp.json();
        }
      } catch (e) {
        console.warn('Erro ao buscar compra via API:', e);
      }
    }
    if (item) {
      abrirDrawerEditarCompraDoItem(item);
    }
  }"""

assert js_drawer_target in content, "js_drawer_target nao encontrado!"
content = content.replace(js_drawer_target, js_drawer_new, 1)

# demo_drawer update
demo_drawer_old = """    if (urlParams.get('demo_drawer') === '1' || urlParams.get('demo_drawer_juros') === '1') {
      setTimeout(() => {
        const compras = {{ (cartao_ativo.compras if (cartao_ativo and cartao_ativo.compras) else []) | tojson }};
        const itemEmp = compras.find(it => it.id === 2725) || (compras.length ? compras[0] : null);
        if (itemEmp) {
          abrirDrawerEditarCompraDoItem(itemEmp);
          const chkRec = document.getElementById('edit-compra-creditar-receita');
          if (chkRec) {
            chkRec.checked = true;
            aoAlternarCreditoReceitaDrawer();
          }
        }
      }, 400);
    }"""

demo_drawer_new = """    if (urlParams.get('demo_drawer') === '1' || urlParams.get('demo_drawer_juros') === '1') {
      setTimeout(() => {
        const compras = {{ (cartao_ativo.compras if (cartao_ativo and cartao_ativo.compras) else []) | tojson }};
        const itemEmp = compras.find(it => it.id === 2725) || (compras.length ? compras[0] : null);
        if (itemEmp && itemEmp.id) {
          abrirEdicaoCompraCartao(itemEmp.id);
          const chkRec = document.getElementById('edit-compra-creditar-receita');
          if (chkRec) {
            chkRec.checked = true;
            aoAlternarCreditoReceitaDrawer();
          }
        }
      }, 400);
    }"""

assert demo_drawer_old in content, "demo_drawer_old nao encontrado!"
content = content.replace(demo_drawer_old, demo_drawer_new, 1)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Todas as alterações em templates/cartoes.html foram aplicadas com sucesso!")

