import sys

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Ajuste do Resumo da Fatura (Col 8, Card central)
old_card_fatura = """          <div class="bg-rose-50/50 dark:bg-slate-950/60 border border-rose-200/50 dark:border-slate-800/80 rounded-xl p-2.5">
            <p class="text-[9px] uppercase tracking-wider text-rose-600 dark:text-rose-400 font-bold leading-tight">
              {% if is_fatura_atual %}Fatura Atual{% elif is_fatura_futura %}Fatura Prevista{% else %}Fatura do Mês{% endif %}
            </p>
            <p class="text-xs sm:text-sm font-black text-rose-600 dark:text-rose-400 mt-0.5 truncate leading-tight">{{ crd.total_fatura | moeda }}</p>
          </div>"""

new_card_fatura = """          <div class="{% if crd.is_fatura_paga %}bg-emerald-50/50 dark:bg-emerald-950/20 border border-emerald-200/50 dark:border-emerald-800/80{% else %}bg-rose-50/50 dark:bg-slate-950/60 border border-rose-200/50 dark:border-slate-800/80{% endif %} rounded-xl p-2.5">
            <p class="text-[9px] uppercase tracking-wider {% if crd.is_fatura_paga %}text-emerald-600 dark:text-emerald-400{% else %}text-rose-600 dark:text-rose-400{% endif %} font-bold leading-tight">
              {% if crd.is_fatura_paga %}Fatura Paga{% elif is_fatura_atual %}Fatura Atual{% elif is_fatura_futura %}Fatura Prevista{% else %}Fatura do Mês{% endif %}
            </p>
            <p class="text-xs sm:text-sm font-black {% if crd.is_fatura_paga %}text-emerald-600 dark:text-emerald-400{% else %}text-rose-600 dark:text-rose-400{% endif %} mt-0.5 truncate leading-tight">{{ crd.total_fatura | moeda }}</p>
          </div>"""

if old_card_fatura in text:
    text = text.replace(old_card_fatura, new_card_fatura, 1)
    print("1. Card Fatura patched!")
else:
    print("1. ERROR: old_card_fatura not found!")

# 2. Ajuste do Badge superior da tabela e Botão Pagar Fatura
old_badge_e_botao = """          {% if is_fatura_atual %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Fatura Aberta
          </span>
          {% elif is_fatura_futura %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/15 text-blue-600 dark:text-blue-400 border border-blue-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span> Fatura Prevista
          </span>
          {% else %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-500/15 text-slate-600 dark:text-slate-400 border border-slate-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-slate-500"></span> Fatura Fechada
          </span>
          {% endif %}
        </div>

        <div class="flex items-center gap-3">
          {% if not is_fatura_atual %}
          <a href="/cartoes?c={{ crd.id }}"
             class="text-[11px] font-semibold text-orange-600 dark:text-orange-400 hover:underline flex items-center gap-1">
            <span>↩</span> Fatura Atual
          </a>
          {% endif %}
          <span class="text-xs text-slate-500 dark:text-slate-400">
            Total desta fatura: <strong class="text-slate-900 dark:text-white font-black text-xs sm:text-sm">{{ crd.total_fatura | moeda }}</strong>
          </span>
          {% if crd.total_fatura > 0 %}
          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition flex items-center gap-1 cursor-pointer">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>
          {% endif %}"""

new_badge_e_botao = """          {% if crd.is_fatura_paga %}
          <span class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 shadow-2xs">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Fatura Paga
          </span>
          {% elif is_fatura_atual %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Fatura Aberta
          </span>
          {% elif is_fatura_futura %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/15 text-blue-600 dark:text-blue-400 border border-blue-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span> Fatura Prevista
          </span>
          {% else %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-500/15 text-slate-600 dark:text-slate-400 border border-slate-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-slate-500"></span> Fatura Fechada
          </span>
          {% endif %}
        </div>

        <div class="flex items-center gap-3">
          {% if not is_fatura_atual %}
          <a href="/cartoes?c={{ crd.id }}"
             class="text-[11px] font-semibold text-orange-600 dark:text-orange-400 hover:underline flex items-center gap-1">
            <span>↩</span> Fatura Atual
          </a>
          {% endif %}
          <span class="text-xs text-slate-500 dark:text-slate-400">
            Total desta fatura: <strong class="text-slate-900 dark:text-white font-black text-xs sm:text-sm">{{ crd.total_fatura | moeda }}</strong>
          </span>
          {% if crd.is_fatura_paga %}
          <div class="flex items-center gap-1.5">
            <span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
              <span>✓ Fatura Paga</span>
            </span>
            <button type="button"
                    onclick="desfazerPagamentoFaturaCartao()"
                    title="Estornar liquidação e reabrir esta fatura"
                    class="px-2 py-1 rounded-lg text-[11px] font-semibold text-slate-500 dark:text-slate-400 hover:text-amber-600 dark:hover:text-amber-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition cursor-pointer flex items-center gap-1">
              <span>↩</span> Desfazer
            </button>
          </div>
          {% elif crd.total_fatura > 0 %}
          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition flex items-center gap-1 cursor-pointer">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>
          {% endif %}"""

if old_badge_e_botao in text:
    text = text.replace(old_badge_e_botao, new_badge_e_botao, 1)
    print("2. Badge e Botao Pagar Fatura patched!")
else:
    print("2. ERROR: old_badge_e_botao not found!")

# 3. Modal Nova Despesa: Inputs com Máscara e Subcategoria como Select
old_modal_inputs = """      <!-- 2. Valores Integrados: Base, Juros e Total na Fatura com Cálculo Inteligente Bidirecional -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor Líquido / Base (R$) *</label>
          <input type="number" step="0.01" min="0.01" id="despesa-cartao-valor" name="valor" required placeholder="0,00"
                 oninput="aoAlterarValorBase()"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs font-bold text-slate-900 dark:text-white focus:border-orange-500 focus:outline-none">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Juros / Encargos (R$)</label>
          <input type="number" step="0.01" min="0" id="despesa-cartao-juros" name="juros" placeholder="0,00" value="0.00"
                 oninput="aoAlterarJuros()"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs font-semibold text-rose-600 dark:text-rose-400 focus:border-rose-500 focus:outline-none">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Total na Fatura (R$) *</label>
          <input type="number" step="0.01" min="0.01" id="despesa-cartao-total-fatura" name="total_fatura" placeholder="0,00"
                 oninput="aoAlterarTotalFatura()"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-orange-300 dark:border-orange-800/80 px-3 py-2 text-xs font-black text-orange-600 dark:text-orange-400 focus:border-orange-500 focus:outline-none">
        </div>
      </div>"""

new_modal_inputs = """      <!-- 2. Valores Integrados: Base, Juros e Total na Fatura com Máscara Monetária BR (Centavos da Direita para a Esquerda) -->
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor Líquido / Base *</label>
          <input type="text" inputmode="numeric" id="despesa-cartao-valor" name="valor" required placeholder="R$ 0,00"
                 oninput="aoDigitarValorBase(this)"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs font-bold text-slate-900 dark:text-white focus:border-orange-500 focus:outline-none">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Juros / Encargos</label>
          <input type="text" inputmode="numeric" id="despesa-cartao-juros" name="juros" placeholder="R$ 0,00" value="R$ 0,00"
                 oninput="aoDigitarJuros(this)"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs font-semibold text-rose-600 dark:text-rose-400 focus:border-rose-500 focus:outline-none">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Total na Fatura *</label>
          <input type="text" inputmode="numeric" id="despesa-cartao-total-fatura" name="total_fatura" placeholder="R$ 0,00"
                 oninput="aoDigitarTotalFatura(this)"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-orange-300 dark:border-orange-800/80 px-3 py-2 text-xs font-black text-orange-600 dark:text-orange-400 focus:border-orange-500 focus:outline-none">
        </div>
      </div>"""

if old_modal_inputs in text:
    text = text.replace(old_modal_inputs, new_modal_inputs, 1)
    print("3. Modal Inputs patched!")
else:
    print("3. ERROR: old_modal_inputs not found!")

# 4. Modal Nova Despesa: Subcategoria como SELECT dinâmico
old_modal_cat_sub = """      <!-- 4. Categoria e Subcategoria -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
          <select id="despesa-cartao-categoria" name="categoria" required onchange="aoMudarCategoriaDespesaCartao()"
                  class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs text-slate-900 dark:text-white focus:border-orange-500 focus:outline-none">
            {% for cat in categorias_despesa %}
            <option value="{{ cat }}">{{ cat }}</option>
            {% endfor %}
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Subcategoria</label>
          <input type="text" id="despesa-cartao-subcategoria" name="subcategoria" placeholder="Opcional"
                 class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs text-slate-900 dark:text-white focus:border-orange-500 focus:outline-none">
        </div>
      </div>"""

new_modal_cat_sub = """      <!-- 4. Categoria e Subcategoria Dinâmica (Padrão Cerbasi) -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
          <select id="despesa-cartao-categoria" name="categoria" required onchange="aoMudarCategoriaDespesaCartao()"
                  class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs font-semibold text-slate-900 dark:text-white focus:border-orange-500 focus:outline-none">
            {% for cat in categorias_despesa %}
            <option value="{{ cat }}">{{ cat }}</option>
            {% endfor %}
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Subcategoria</label>
          <select id="despesa-cartao-subcategoria" name="subcategoria"
                  class="w-full rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 px-3 py-2 text-xs font-semibold text-slate-900 dark:text-white focus:border-orange-500 focus:outline-none">
            <option value="">Selecione a subcategoria...</option>
          </select>
        </div>
      </div>"""

if old_modal_cat_sub in text:
    text = text.replace(old_modal_cat_sub, new_modal_cat_sub, 1)
    print("4. Modal Cat/Sub patched!")
else:
    print("4. ERROR: old_modal_cat_sub not found!")

# 5. Drawer de Edição: Valores com Máscara e Subcategoria dinâmica
old_drawer_campos = """      <!-- Valor Base e Juros / Encargos -->
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor Base (R$) *</label>
          <input type="number" step="0.01" min="0.01" id="edit-compra-valor" name="valor" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-bold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Juros / Encargos (R$)</label>
          <input type="number" step="0.01" min="0" id="edit-compra-juros" name="juros" placeholder="0.00"
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-rose-600 dark:text-rose-400 focus:outline-none focus:ring-2 focus:ring-rose-500">
        </div>
      </div>

      <!-- Data da Compra e Vencimento da Fatura -->
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Data da Compra *</label>
          <input type="date" id="edit-compra-data-compra" name="data_compra" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Vencimento Fatura</label>
          <input type="date" id="edit-compra-data" name="data" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
        </div>
      </div>

      <!-- Categoria -->
      <div>
        <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
        <select id="edit-compra-categoria" name="categoria" required
                class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
          {% for cat in categorias_despesa %}
          <option value="{{ cat }}">{{ cat }}</option>
          {% endfor %}
        </select>
      </div>"""

new_drawer_campos = """      <!-- Valor Base e Juros / Encargos com Máscara Monetária -->
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor Base *</label>
          <input type="text" inputmode="numeric" id="edit-compra-valor" name="valor" required placeholder="R$ 0,00"
                 oninput="aoDigitarMoedaGenerico(this)"
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-bold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Juros / Encargos</label>
          <input type="text" inputmode="numeric" id="edit-compra-juros" name="juros" placeholder="R$ 0,00" value="R$ 0,00"
                 oninput="aoDigitarMoedaGenerico(this)"
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-rose-600 dark:text-rose-400 focus:outline-none focus:ring-2 focus:ring-rose-500">
        </div>
      </div>

      <!-- Data da Compra e Vencimento da Fatura -->
      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Data da Compra *</label>
          <input type="date" id="edit-compra-data-compra" name="data_compra" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Vencimento Fatura</label>
          <input type="date" id="edit-compra-data" name="data" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
        </div>
      </div>

      <!-- Categoria e Subcategoria Dinâmica (Padrão Cerbasi) -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
          <select id="edit-compra-categoria" name="categoria" required onchange="aoMudarCategoriaEditCompra()"
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
            {% for cat in categorias_despesa %}
            <option value="{{ cat }}">{{ cat }}</option>
            {% endfor %}
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Subcategoria</label>
          <select id="edit-compra-subcategoria" name="subcategoria"
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-orange-500">
            <option value="">Selecione a subcategoria...</option>
          </select>
        </div>
      </div>"""

if old_drawer_campos in text:
    text = text.replace(old_drawer_campos, new_drawer_campos, 1)
    print("5. Drawer Campos patched!")
else:
    print("5. ERROR: old_drawer_campos not found!")

with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
    f.write(text)

