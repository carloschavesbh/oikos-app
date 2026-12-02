import re

def aplicar():
    with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Remover o botão duplicado "+ Despesa" de dentro do card de limites
    padrao_botao_duplicado = r'''\s*<button type="button"\s+onclick='abrirModalDespesaCartao\(\{\{\s*crd\.id\s*\}\}\)'\s+class="[^"]*"\s+title="Lançar compra neste cartão">\s*<span>\+</span>\s*Despesa\s*</button>'''
    content, n1 = re.subn(padrao_botao_duplicado, '', content)
    print(f"Botão duplicado removido: {n1 > 0}")

    # 2. Atualizar label de Fatura Atual para refletir o mês selecionado
    antigo_label_fatura = '<p class="text-[9px] uppercase tracking-wider text-rose-600 dark:text-rose-400 font-bold leading-tight">Fatura Atual</p>'
    novo_label_fatura = '''<p class="text-[9px] uppercase tracking-wider text-rose-600 dark:text-rose-400 font-bold leading-tight">
              {% if is_fatura_atual %}Fatura Atual{% elif is_fatura_futura %}Fatura Prevista{% else %}Fatura do Mês{% endif %}
            </p>'''
    if antigo_label_fatura in content:
        content = content.replace(antigo_label_fatura, novo_label_fatura, 1)
        print("Label de fatura no card de limites atualizado com sucesso!")

    # 3. Adicionar barra de navegação de faturas acima da tabela
    bloco_tabela_inicio = '''    <!-- TABELA DE LANÇAMENTOS REAIS DA FATURA -->
    <div class="space-y-2">
      <div class="flex items-center justify-between">
        <h2 class="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
          <span>🛒</span> Lançamentos da Fatura • {{ crd.nome }}
        </h2>
        <span class="text-[11px] text-slate-500 dark:text-slate-400">
          Total: <strong class="text-slate-800 dark:text-white font-bold">{{ crd.compras | length }}</strong> lançamentos ({{ crd.total_fatura | moeda }})
        </span>
      </div>'''

    novo_bloco_fatura_nav = '''    <!-- TABELA DE LANÇAMENTOS REAIS DA FATURA -->
    <div class="space-y-3">
      <!-- Barra de Navegação de Faturas / Meses -->
      <div class="flex flex-wrap items-center justify-between gap-3 bg-white dark:bg-slate-900/90 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 shadow-2xs">
        <div class="flex items-center gap-2">
          <a href="/cartoes?c={{ crd.id }}&mes={{ mes_ant }}&ano={{ ano_ant }}"
             class="w-7 h-7 flex items-center justify-center rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300 transition"
             title="Fatura Anterior ({{ mes_ant }}/{{ ano_ant }})">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
          </a>
          <span class="text-xs sm:text-sm font-bold text-slate-800 dark:text-slate-100 font-mono flex items-center gap-1.5">
            <span>📅</span> {{ nome_mes_ano }}
          </span>
          <a href="/cartoes?c={{ crd.id }}&mes={{ mes_prox }}&ano={{ ano_prox }}"
             class="w-7 h-7 flex items-center justify-center rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-600 dark:text-slate-300 transition"
             title="Próxima Fatura ({{ mes_prox }}/{{ ano_prox }})">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>
          </a>

          {% if is_fatura_atual %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Fatura Atual (Aberta)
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
        </div>
      </div>'''

    if bloco_tabela_inicio in content:
        content = content.replace(bloco_tabela_inicio, novo_bloco_fatura_nav, 1)
        print("Barra de navegação de faturas inserida!")

    # 4. Limpar descrição na tabela de compras
    antiga_desc = '<span class="font-bold text-slate-800 dark:text-slate-200 truncate">{{ item.descricao }}</span>'
    nova_desc = '<span class="font-bold text-slate-800 dark:text-slate-200 truncate">{{ item.descricao_limpa or item.descricao }}</span>'
    if antiga_desc in content:
        content = content.replace(antiga_desc, nova_desc, 1)
        print("Descrição limpa na tabela aplicada!")

    # 5. Adicionar Editar e Excluir no menu "⋯"
    antigo_menu = '''                    <div id="menu-card-item-{{ item.id }}" 
                         class="menu-dropdown-cartao hidden absolute right-0 top-full mt-1 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200 text-left">
                      <a href="/lancamentos?id={{ item.id }}" 
                         class="flex items-center gap-2 px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 transition">
                        <span>🔍</span> Ver em Lançamentos
                      </a>
                    </div>'''

    novo_menu = '''                    <div id="menu-card-item-{{ item.id }}" 
                         class="menu-dropdown-cartao hidden absolute right-0 top-full mt-1 w-44 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200 text-left">
                      <button type="button"
                              onclick='abrirModalEditarCompraCartao({{ item.id }}, {{ (item.descricao_limpa or item.descricao) | tojson }}, {{ item.valor }}, {{ item.categoria | tojson }}, {{ item.data | tojson }}, {{ (item.titular or "Carlos") | tojson }})'
                              class="w-full flex items-center gap-2 px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 transition text-left cursor-pointer">
                        <span>✏️</span> Editar Compra
                      </button>
                      <button type="button"
                              onclick='excluirCompraCartao({{ item.id }}, {{ (item.descricao_limpa or item.descricao) | tojson }}, {{ 1 if (item.total_parcelas_compra and item.total_parcelas_compra > 1) else 0 }})'
                              class="w-full flex items-center gap-2 px-3 py-1.5 hover:bg-rose-50 dark:hover:bg-rose-950/40 text-rose-600 dark:text-rose-400 transition text-left cursor-pointer">
                        <span>🗑️</span> Excluir Compra
                      </button>
                      <a href="/lancamentos?id={{ item.id }}" 
                         class="flex items-center gap-2 px-3 py-1.5 hover:bg-slate-50 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 border-t border-slate-100 dark:border-slate-800 transition">
                        <span>🔍</span> Ver em Lançamentos
                      </a>
                    </div>'''

    if antigo_menu in content:
        content = content.replace(antigo_menu, novo_menu, 1)
        print("Menu acoes atualizado com Editar e Excluir!")

    # 6. Adicionar Modal de Editar Compra do Cartão
    modal_editar_html = '''<!-- MODAL EDITAR COMPRA DO CARTÃO -->
<div id="modal-editar-compra-cartao" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 backdrop-blur-xs p-4 overflow-y-auto">
  <div class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl max-w-md w-full p-5 shadow-2xl space-y-4 my-auto">
    <div class="flex items-center justify-between border-b border-slate-200 dark:border-slate-800 pb-3">
      <div>
        <h3 class="text-base font-black text-slate-900 dark:text-white flex items-center gap-2">
          <span>✏️</span> Editar Compra no Cartão
        </h3>
        <p class="text-xs text-slate-500 dark:text-slate-400">Altere descrição, valor, categoria ou responsável</p>
      </div>
      <button type="button" onclick="fecharModalEditarCompraCartao()" class="text-slate-400 hover:text-slate-600 dark:hover:text-white p-1 rounded-lg">✕</button>
    </div>

    <form id="form-editar-compra-cartao" onsubmit="salvarEdicaoCompraCartao(event)" class="space-y-3.5">
      <input type="hidden" id="edit-compra-id" name="id">

      <div>
        <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Descrição da Compra *</label>
        <input type="text" id="edit-compra-desc" name="descricao" required
               class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-hidden focus:ring-2 focus:ring-orange-500">
      </div>

      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor (R$) *</label>
          <input type="number" step="0.01" min="0.01" id="edit-compra-valor" name="valor" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-bold text-slate-800 dark:text-slate-200 focus:outline-hidden focus:ring-2 focus:ring-orange-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Data / Vencimento *</label>
          <input type="date" id="edit-compra-data" name="data" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-hidden focus:ring-2 focus:ring-orange-500">
        </div>
      </div>

      <div class="grid grid-cols-2 gap-3">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
          <select id="edit-compra-categoria" name="categoria" required
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-hidden focus:ring-2 focus:ring-orange-500">
            {% for cat in categorias_despesa %}
            <option value="{{ cat }}">{{ cat }}</option>
            {% endfor %}
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Responsável *</label>
          <select id="edit-compra-titular" name="titular" required
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-800 dark:text-slate-200 focus:outline-hidden focus:ring-2 focus:ring-orange-500">
            {% for resp in responsaveis %}
            <option value="{{ resp }}">{{ resp }}</option>
            {% endfor %}
          </select>
        </div>
      </div>

      <div class="flex items-center justify-end gap-2 pt-3 border-t border-slate-200 dark:border-slate-800">
        <button type="button" onclick="fecharModalEditarCompraCartao()"
                class="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition">
          Cancelar
        </button>
        <button type="submit" id="btn-salvar-edicao-compra"
                class="px-4 py-2 rounded-xl text-xs font-bold text-white bg-orange-600 hover:bg-orange-500 shadow-sm transition flex items-center gap-1.5">
          <span>💾</span> Salvar Alterações
        </button>
      </div>
    </form>
  </div>
</div>
'''

    if "modal-editar-compra-cartao" not in content:
        # Inserir antes de {% endblock %}
        target_endblock = "{% endblock %}"
        pos_eb = content.rfind(target_endblock)
        if pos_eb != -1:
            content = content[:pos_eb] + modal_editar_html + "\n\n" + content[pos_eb:]
            print("Modal de edição de compra inserido!")

    # 7. Funções JS de Edição e Exclusão
    js_edicao = '''  function abrirModalEditarCompraCartao(id, descricao, valor, categoria, data, titular) {
    document.getElementById('edit-compra-id').value = id;
    document.getElementById('edit-compra-desc').value = descricao || '';
    document.getElementById('edit-compra-valor').value = valor || '';
    document.getElementById('edit-compra-data').value = (data || '').substring(0, 10);

    const selCat = document.getElementById('edit-compra-categoria');
    if (selCat) {
      for (let i = 0; i < selCat.options.length; i++) {
        if (selCat.options[i].value === categoria) {
          selCat.selectedIndex = i;
          break;
        }
      }
    }

    const selTit = document.getElementById('edit-compra-titular');
    if (selTit) {
      for (let i = 0; i < selTit.options.length; i++) {
        if (selTit.options[i].value === titular) {
          selTit.selectedIndex = i;
          break;
        }
      }
    }

    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    const modal = document.getElementById('modal-editar-compra-cartao');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
  }

  function fecharModalEditarCompraCartao() {
    const modal = document.getElementById('modal-editar-compra-cartao');
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  async function salvarEdicaoCompraCartao(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-salvar-edicao-compra');
    btn.disabled = true;
    btn.innerHTML = '<span>⏳</span> Salvando...';

    const id = document.getElementById('edit-compra-id').value;
    const descricao = document.getElementById('edit-compra-desc').value.trim();
    const valor = parseFloat(document.getElementById('edit-compra-valor').value || '0');
    const data = document.getElementById('edit-compra-data').value;
    const categoria = document.getElementById('edit-compra-categoria').value;
    const titular = document.getElementById('edit-compra-titular').value;

    try {
      const resp = await fetch(`/api/cartoes/compras/${id}/editar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, descricao, valor, data, categoria, titular })
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.reload();
      } else {
        alert(res.erro || 'Erro ao salvar alterações da compra.');
        btn.disabled = false;
        btn.innerHTML = '<span>💾</span> Salvar Alterações';
      }
    } catch (err) {
      alert('Erro de conexão ao salvar alterações.');
      btn.disabled = false;
      btn.innerHTML = '<span>💾</span> Salvar Alterações';
    }
  }

  async function excluirCompraCartao(id, descricao, isParcelado) {
    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    let excluirFuturas = false;
    if (isParcelado) {
      const respPrompt = confirm(`A compra "${descricao}" é parcelada.\\n\\nClique em [OK] para excluir esta e TODAS as parcelas futuras.\\nOu clique em [Cancelar] para manter as demais.`);
      excluirFuturas = respPrompt;
      if (!respPrompt) {
        const confirmarSoEssa = confirm(`Deseja realmente excluir APENAS esta parcela da compra "${descricao}"?`);
        if (!confirmarSoEssa) return;
      }
    } else {
      if (!confirm(`Deseja realmente excluir a compra "${descricao}" da fatura?`)) {
        return;
      }
    }

    try {
      const resp = await fetch(`/api/cartoes/compras/${id}/excluir`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, excluir_futuras: excluirFuturas })
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.reload();
      } else {
        alert(res.erro || 'Erro ao excluir compra do cartão.');
      }
    } catch (err) {
      alert('Erro de conexão ao excluir compra.');
    }
  }
'''

    if "abrirModalEditarCompraCartao" not in content:
        # Inserir antes de </script>
        target_script = "</script>"
        pos_sc = content.rfind(target_script)
        if pos_sc != -1:
            content = content[:pos_sc] + "\n" + js_edicao + "\n" + content[pos_sc:]
            print("Funções JS de edição e exclusão adicionadas com sucesso!")

    with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("templates/cartoes.html atualizado!")

if __name__ == '__main__':
    aplicar()
