# -*- coding: utf-8 -*-

with open("templates/pagaleve.html", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Categoria no modal de nova compra Paga Leve
alvo_cat_pl = """        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">Categoria *</label>
          <select id="pl-nova-categoria"
            class="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-xs text-white focus:border-amber-400 focus:outline-none">
            <option value="Medicamentos">Medicamentos / Farmácia</option>
            <option value="Alimentação">Alimentação / Mercado</option>
            <option value="Moradia/Contas">Moradia / Contas</option>
            <option value="Pessoal">Pessoal</option>
            <option value="Manutenção Veículo">Manutenção Veículo</option>
            <option value="Eletrodomésticos">Eletrodomésticos</option>
            <option value="Outros">Outros</option>
          </select>
        </div>"""

subst_cat_pl = """        <div>
          <div class="flex items-center justify-between mb-1">
            <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-400">Categoria</label>
            <button type="button" onclick="alternarNovaCategoriaPl()" id="btn-toggle-nova-cat-pl" class="text-[10px] text-amber-400 hover:underline font-semibold cursor-pointer">
              + Nova
            </button>
          </div>
          <select id="pl-nova-categoria"
            class="w-full rounded-xl bg-slate-950 border border-slate-800 px-3 py-2 text-xs text-white focus:border-amber-400 focus:outline-none">
            <option value="Sem categoria">Sem categoria</option>
            {% if categorias_subcategorias %}
              {% for cat_nome in categorias_subcategorias.keys() %}
              <option value="{{ cat_nome }}">{{ cat_nome }}</option>
              {% endfor %}
            {% else %}
              <option value="Medicamentos">Medicamentos</option>
              <option value="Alimentação">Alimentação</option>
              <option value="Moradia/Contas">Moradia/Contas</option>
              <option value="Transporte">Transporte</option>
              <option value="Saúde">Saúde</option>
              <option value="Pessoal">Pessoal</option>
              <option value="Outros">Outros</option>
            {% endif %}
          </select>
          <input type="text" id="pl-nova-categoria-custom" placeholder="Nova categoria..."
            class="hidden w-full mt-1.5 rounded-xl bg-slate-950 border border-amber-400 px-3 py-1.5 text-xs text-white focus:outline-none">
        </div>"""

assert alvo_cat_pl in content, "Alvo Categoria PL não encontrado!"
content = content.replace(alvo_cat_pl, subst_cat_pl, 1)

# 2. Exibição de categoria nos cards de contratos (caso esteja vazia, exibir Sem categoria)
content = content.replace("Categoria: <span class=\"text-slate-300\">{{ c.categoria }}</span>",
                          "Categoria: <span class=\"text-slate-300\">{{ c.categoria or 'Sem categoria' }}</span>")

# 3. JavaScript: função alternarNovaCategoriaPl e leitura no salvarNovaCompraPl
alvo_js_salvar = """    const payload = {
      descricao: document.getElementById('pl-nova-descricao').value.trim(),
      titular: document.getElementById('pl-nova-titular').value,
      categoria: document.getElementById('pl-nova-categoria').value,"""

subst_js_salvar = """    let categoriaPl = document.getElementById('pl-nova-categoria').value;
    const catCustomPl = document.getElementById('pl-nova-categoria-custom');
    if (catCustomPl && !catCustomPl.classList.contains('hidden') && catCustomPl.value.trim()) {
      categoriaPl = catCustomPl.value.trim();
    }

    const payload = {
      descricao: document.getElementById('pl-nova-descricao').value.trim(),
      titular: document.getElementById('pl-nova-titular').value,
      categoria: categoriaPl,"""

assert alvo_js_salvar in content, "Alvo JS Salvar PL não encontrado!"
content = content.replace(alvo_js_salvar, subst_js_salvar, 1)

alvo_js_func = """  function fecharModalNovaCompraPl() {"""

subst_js_func = """  function alternarNovaCategoriaPl() {
    const inp = document.getElementById('pl-nova-categoria-custom');
    const btn = document.getElementById('btn-toggle-nova-cat-pl');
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

  function fecharModalNovaCompraPl() {"""

assert alvo_js_func in content, "Alvo JS Func PL não encontrado!"
content = content.replace(alvo_js_func, subst_js_func, 1)

with open("templates/pagaleve.html", "w", encoding="utf-8") as f:
    f.write(content)

print("Ajustes em templates/pagaleve.html aplicados com sucesso!")

