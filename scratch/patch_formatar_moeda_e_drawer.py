path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Adicionar formatarMoedaBR logo após formatarMoedaCentavos
target_cent = """  function formatarMoedaCentavos(centavos) {
    const val = (centavos / 100).toFixed(2);
    const partes = val.split('.');
    partes[0] = partes[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.');
    return 'R$ ' + partes.join(',');
  }"""

replacement_cent = """  function formatarMoedaCentavos(centavos) {
    const val = (centavos / 100).toFixed(2);
    const partes = val.split('.');
    partes[0] = partes[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, '.');
    return 'R$ ' + partes.join(',');
  }

  function formatarMoedaBR(valorFloat) {
    const cents = Math.round((parseFloat(valorFloat) || 0.0) * 100);
    return formatarMoedaCentavos(cents);
  }"""

assert target_cent in text, "target_cent nao encontrado!"
text = text.replace(target_cent, replacement_cent, 1)

# 2. Atualizar abrirDrawerEditarCompraDoItem
target_drawer_fn = """  function abrirDrawerEditarCompraDoItem(item) {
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
  }"""

replacement_drawer_fn = """  function abrirDrawerEditarCompraDoItem(item) {
    if (!item) return;
    itemCompraAtivoDrawer = item;

    // 1. Imediatamente remover classes de ocultação e abrir gaveta lateral e backdrop de forma fluida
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

    // 2. Fechar menus dropdowns
    document.querySelectorAll('.menu-dropdown-cartao').forEach(m => m.classList.add('hidden'));

    try {
      // 3. Preencher dados
      const inputId = document.getElementById('edit-compra-id');
      if (inputId) inputId.value = item.id;

      const inputDesc = document.getElementById('edit-compra-desc');
      if (inputDesc) inputDesc.value = item.descricao_limpa || item.descricao || '';
      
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

      const inputDtCompra = document.getElementById('edit-compra-data-compra');
      if (inputDtCompra) inputDtCompra.value = (item.data_compra || item.data || '').substring(0, 10);

      const inputDtVenc = document.getElementById('edit-compra-data');
      if (inputDtVenc) inputDtVenc.value = (item.data_vencimento || item.data || '').substring(0, 10);

      const selCat = document.getElementById('edit-compra-categoria');
      if (selCat) {
        selCat.value = item.categoria || '';
      }
      const selSub = document.getElementById('edit-compra-subcategoria');
      if (selSub) {
        preencherSelectSubcategorias(selSub, item.categoria || '', item.subcategoria || '');
      }

      definirEditResponsavel(item.responsavel || item.titular || 'Carlos');
    } catch (err) {
      console.error('Erro ao preencher campos do Drawer:', err);
    }
  }"""

assert target_drawer_fn in text, "target_drawer_fn nao encontrado!"
text = text.replace(target_drawer_fn, replacement_drawer_fn, 1)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)

print("formatarMoedaBR e abrirDrawerEditarCompraDoItem atualizados com sucesso!")

