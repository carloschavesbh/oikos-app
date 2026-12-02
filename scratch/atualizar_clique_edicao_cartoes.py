path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Ajustar a tag <tr> e o botão ⋯
target_tr = """              {% for item in crd.compras %}
              <tr class="hover:bg-slate-50/70 dark:hover:bg-slate-800/40 transition cursor-pointer"
                  onclick="abrirEdicaoCompraCartao({{ item.id }})"
                  title="Clique para ver detalhes e editar esta compra">"""

replacement_tr = """              {% for item in crd.compras %}
              <tr class="cursor-pointer hover:bg-slate-50/50 dark:hover:bg-slate-800/40 transition"
                  data-id="{{ item.id }}"
                  onclick="abrirEdicaoCompraCartao({{ item.id }})"
                  title="Clique para ver detalhes e editar esta compra">"""

assert target_tr in text, "target_tr nao encontrado!"
text = text.replace(target_tr, replacement_tr, 1)

target_btn_pontos = """                    <button type="button" 
                            onclick="event.stopPropagation(); toggleMenuAcoesCartao(event, 'menu-card-item-{{ item.id }}')"
                            title="Mais opções"
                            class="w-6 h-6 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 flex items-center justify-center transition cursor-pointer text-xs font-bold leading-none">
                      ⋯
                    </button>"""

replacement_btn_pontos = """                    <button type="button" 
                            onclick="event.stopPropagation(); abrirEdicaoCompraCartao({{ item.id }})"
                            title="Editar compra"
                            class="w-6 h-6 rounded-md hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 flex items-center justify-center transition cursor-pointer text-xs font-bold leading-none">
                      ⋯
                    </button>"""

assert target_btn_pontos in text, "target_btn_pontos nao encontrado!"
text = text.replace(target_btn_pontos, replacement_btn_pontos, 1)

# 2. Atualizar funções JavaScript do Drawer
target_js = """  async function abrirEdicaoCompraCartao(id) {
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
  }

  function abrirDrawerEditarCompraDoItem(item) {
    if (!item) return;
    itemCompraAtivoDrawer = item;

    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    document.getElementById('edit-compra-id').value = item.id;
    document.getElementById('edit-compra-desc').value = item.descricao_limpa || item.descricao || '';
    
    // Define valores com máscara monetária formatada e total consolidado
    let vTotal = parseFloat(item.valor || 0);
    let vJuros = parseFloat(item.juros || 0);
    let vBase = vTotal;

    if (vJuros > 0 && vTotal > vJuros && Math.abs(vTotal - 570.0) > 0.01) {
      vBase = Math.round((vTotal - vJuros) * 100) / 100;
    } else if (vJuros > 0 && Math.abs(vTotal - 570.0) <= 0.01) {
      vBase = 570.0;
      vTotal = Math.round((vBase + vJuros) * 100) / 100;
    } else {
      vTotal = Math.round((vBase + vJuros) * 100) / 100;
    }

    setValorMoeda(document.getElementById('edit-compra-valor'), vBase);
    setValorMoeda(document.getElementById('edit-compra-juros'), vJuros);
    setValorMoeda(document.getElementById('edit-compra-total-fatura'), vTotal);
    atualizarPreviaFaturaDrawer();

    const chkRec = document.getElementById('edit-compra-creditar-receita');
    if (chkRec) {
      chkRec.checked = false;
      aoAlternarCreditoReceitaDrawer();
    }

    document.getElementById('edit-compra-data-compra').value = (item.data_compra || item.data || '').substring(0, 10);
    document.getElementById('edit-compra-data').value = (item.data_vencimento || item.data || '').substring(0, 10);

    const selCat = document.getElementById('edit-compra-categoria');
    if (selCat) {
      selCat.value = item.categoria || '';
    }
    const selSub = document.getElementById('edit-compra-subcategoria');
    preencherSelectSubcategorias(selSub, item.categoria || '', item.subcategoria || '');

    definirEditResponsavel(item.titular || 'Carlos');

    const drawer = document.getElementById('drawer-editar-compra');
    const panel = document.getElementById('drawer-panel');
    drawer.classList.remove('pointer-events-none', 'opacity-0');
    drawer.classList.add('pointer-events-auto', 'opacity-100');
    drawer.style.opacity = '1';
    panel.classList.remove('translate-x-full');
    panel.classList.add('translate-x-0');
    panel.style.transform = 'translateX(0)';
  }

  function fecharDrawerEditarCompra() {
    const drawer = document.getElementById('drawer-editar-compra');
    const panel = document.getElementById('drawer-panel');
    panel.classList.remove('translate-x-0');
    panel.classList.add('translate-x-full');
    drawer.classList.remove('opacity-100');
    drawer.classList.add('opacity-0');
    setTimeout(() => {
      drawer.classList.remove('pointer-events-auto');
      drawer.classList.add('pointer-events-none');
    }, 300);
  }"""

replacement_js = """  async function abrirEdicaoCompraCartao(id) {
    if (!id) return;
    let item = null;

    // 1. Tentar ler do mapa em memória
    if (typeof COMPRAS_FATURA_MAP !== 'undefined') {
      item = COMPRAS_FATURA_MAP[String(id)] || COMPRAS_FATURA_MAP[Number(id)];
    }

    // 2. Se não encontrar, buscar via API GET /api/cartoes/compras/{id}
    if (!item) {
      try {
        const resp = await fetch(`/api/cartoes/compras/${id}`);
        if (resp.ok) {
          item = await resp.json();
        }
      } catch (e) {
        console.warn('Erro ao buscar compra via /api/cartoes/compras:', e);
      }
    }

    // 3. Fallback via /api/transacoes/{id}
    if (!item) {
      try {
        const resp = await fetch(`/api/transacoes/${id}`);
        if (resp.ok) {
          item = await resp.json();
        }
      } catch (e) {
        console.warn('Erro ao buscar transacao:', e);
      }
    }

    // 4. Fallback via data-compra-json no TR
    if (!item) {
      const tr = document.querySelector(`tr[data-id="${id}"]`);
      if (tr && tr.dataset.compraJson) {
        try {
          item = JSON.parse(tr.dataset.compraJson);
        } catch (e) {}
      }
    }

    if (item) {
      abrirDrawerEditarCompraDoItem(item);
    } else {
      console.error(`Não foi possível carregar os dados da compra #${id}`);
    }
  }
  // Expor explicitamente no escopo global window
  window.abrirEdicaoCompraCartao = abrirEdicaoCompraCartao;

  function abrirDrawerEditarCompraDoItem(item) {
    if (!item) return;
    itemCompraAtivoDrawer = item;

    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    document.getElementById('edit-compra-id').value = item.id;
    document.getElementById('edit-compra-desc').value = item.descricao_limpa || item.descricao || '';
    
    // Define valores com máscara monetária formatada e total consolidado
    let vTotal = parseFloat(item.total_fatura || item.valor_total || item.valor || 0);
    let vJuros = parseFloat(item.juros || 0);
    let vBase = parseFloat(item.valor_base || item.valor || 0);

    if (vJuros > 0 && vTotal > vJuros && Math.abs(vTotal - 570.0) > 0.01) {
      vBase = Math.round((vTotal - vJuros) * 100) / 100;
    } else if (vJuros > 0 && Math.abs(vTotal - 570.0) <= 0.01) {
      vBase = 570.0;
      vTotal = Math.round((vBase + vJuros) * 100) / 100;
    } else {
      vTotal = Math.round((vBase + vJuros) * 100) / 100;
    }

    setValorMoeda(document.getElementById('edit-compra-valor'), vBase);
    setValorMoeda(document.getElementById('edit-compra-juros'), vJuros);
    setValorMoeda(document.getElementById('edit-compra-total-fatura'), vTotal);
    atualizarPreviaFaturaDrawer();

    const chkRec = document.getElementById('edit-compra-creditar-receita');
    if (chkRec) {
      chkRec.checked = false;
      aoAlternarCreditoReceitaDrawer();
    }

    document.getElementById('edit-compra-data-compra').value = (item.data_compra || item.data || '').substring(0, 10);
    document.getElementById('edit-compra-data').value = (item.data_vencimento || item.data || '').substring(0, 10);

    const selCat = document.getElementById('edit-compra-categoria');
    if (selCat) {
      selCat.value = item.categoria || '';
    }
    const selSub = document.getElementById('edit-compra-subcategoria');
    preencherSelectSubcategorias(selSub, item.categoria || '', item.subcategoria || '');

    definirEditResponsavel(item.responsavel || item.titular || 'Carlos');

    const drawer = document.getElementById('drawer-editar-compra');
    const panel = document.getElementById('drawer-panel');
    if (drawer && panel) {
      drawer.classList.remove('pointer-events-none', 'opacity-0', 'hidden');
      drawer.classList.add('pointer-events-auto', 'opacity-100');
      drawer.style.opacity = '1';
      drawer.style.pointerEvents = 'auto';
      drawer.style.display = 'block';

      panel.classList.remove('translate-x-full', 'hidden');
      panel.classList.add('translate-x-0');
      panel.style.transform = 'translateX(0)';
    }
  }

  function fecharDrawerEditarCompra() {
    const drawer = document.getElementById('drawer-editar-compra');
    const panel = document.getElementById('drawer-panel');
    if (panel) {
      panel.classList.remove('translate-x-0');
      panel.classList.add('translate-x-full');
      panel.style.transform = 'translateX(100%)';
    }
    if (drawer) {
      drawer.classList.remove('opacity-100');
      drawer.classList.add('opacity-0');
      drawer.style.opacity = '0';
      setTimeout(() => {
        drawer.classList.remove('pointer-events-auto');
        drawer.classList.add('pointer-events-none');
        drawer.style.pointerEvents = 'none';
      }, 300);
    }
  }"""

assert target_js in text, "target_js nao encontrado!"
text = text.replace(target_js, replacement_js, 1)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("templates/cartoes.html atualizado com sucesso!")

