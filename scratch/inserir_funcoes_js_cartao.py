def inserir_funcoes():
    with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
        content = f.read()

    js_code = '''
  function abrirModalEditarCompraCartao(id, descricao, valor, categoria, data, titular) {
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

    if "function abrirModalEditarCompraCartao" not in content:
        pos_script_end = content.rfind("</script>")
        if pos_script_end != -1:
            content = content[:pos_script_end] + js_code + "\n" + content[pos_script_end:]
            with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
                f.write(content)
            print("Funcoes JS inseridas com sucesso!")
        else:
            print("Tag </script> nao encontrada!")
    else:
        print("Funcoes ja existem!")

if __name__ == '__main__':
    inserir_funcoes()

