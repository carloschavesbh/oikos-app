with open('templates/pagaleve.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace('\r\n', '\n')

# 1. No botão do template de parcela individual, passar p.valor
old_btn_pl = "onclick='baixarParcelaPl({{ p.id }}, {{ p.descricao | tojson }})'"
new_btn_pl = "onclick='baixarParcelaPl({{ p.id }}, {{ p.descricao | tojson }}, {{ p.valor }})'"

if old_btn_pl in c:
    c = c.replace(old_btn_pl, new_btn_pl)
    print('[OK] Botao individual de parcela Paga Leve atualizado com valor')
else:
    print('[AVISO] old_btn_pl nao encontrado')

# 2. Atualizar funcoes JS baixarParcelaPl e pagarParcelasSelecionadasPl
old_js_pl = '''  async function pagarParcelasSelecionadasPl() {
    const marcados = Array.from(document.querySelectorAll('.chk-parcela-pl:checked'));
    if (!marcados.length) return;

    const ids = marcados.map(el => parseInt(el.dataset.id, 10));
    const total = marcados.reduce((acc, el) => acc + parseFloat(el.dataset.valor || '0'), 0);
    const contaSelect = document.getElementById('select-conta-lote-pl');
    const contaId = parseInt(contaSelect.value || '1', 10);

    if (!confirm(`Confirmar a liquidação de ${ids.length} parcela(s) no valor total de ${formatarMoedaJS(total)}?`)) {
      return;
    }

    const btn = document.getElementById('btn-confirmar-lote-pl');
    btn.disabled = true;
    btn.textContent = '⏳ Liquidando...';

    try {
      const res = await fetch('/api/pagaleve/pagar-selecionadas', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          parcela_ids: ids,
          conta_id: contaId
        })
      });
      const data = await res.json();
      if (res.ok && data.sucesso) {
        if (typeof showToast === 'function') showToast('Parcelas Liquidadas!', data.mensagem);
        setTimeout(() => location.reload(), 600);
      } else {
        alert(data.erro || 'Erro ao liquidar parcelas selecionadas.');
        btn.disabled = false;
        atualizarBarraSelecionadasPl();
      }
    } catch (err) {
      alert('Erro de conexão ao liquidar parcelas.');
      btn.disabled = false;
      atualizarBarraSelecionadasPl();
    }
  }

  // Baixa individual rápida
  async function baixarParcelaPl(id, desc) {
    const btn = document.getElementById(`btn-baixa-pl-${id}`);
    if (btn) {
      btn.disabled = true;
      btn.textContent = '⏳...';
    }

    try {
      const res = await fetch(`/api/baixa/${id}`, { method: 'POST' });
      const data = await res.json();
      if (data.sucesso) {
        if (typeof showToast === 'function') showToast('Parcela Baixada!', data.mensagem);
        setTimeout(() => location.reload(), 600);
      } else {
        if (typeof showToast === 'function') showToast('Erro ao Baixar', data.erro || 'Falha na operação', true);
        if (btn) {
          btn.disabled = false;
          btn.textContent = '⚡ Baixar';
        }
      }
    } catch (err) {
      if (typeof showToast === 'function') showToast('Erro de Conexão', err.message, true);
      if (btn) {
        btn.disabled = false;
        btn.textContent = '⚡ Baixar';
      }
    }
  }'''

new_js_pl = '''  function pagarParcelasSelecionadasPl() {
    const marcados = Array.from(document.querySelectorAll('.chk-parcela-pl:checked'));
    if (!marcados.length) return;

    const ids = marcados.map(el => parseInt(el.dataset.id, 10));
    const total = marcados.reduce((acc, el) => acc + parseFloat(el.dataset.valor || '0'), 0);
    const contaSelect = document.getElementById('select-conta-lote-pl');
    const contaId = parseInt(contaSelect?.value || '1', 10);

    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        modo: 'pagaleve',
        ids: ids,
        desc: `Paga Leve (${ids.length} parcelas selecionadas)`,
        valorOriginal: total,
        contaId: contaId,
        titulo: 'Pagar Parcelas Selecionadas'
      });
      return;
    }
  }

  // Baixa individual com Modal Unificado (Juros, Desconto e Total Dinâmico)
  function baixarParcelaPl(id, desc, valor) {
    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        modo: 'individual',
        id: id,
        desc: desc,
        valorOriginal: valor || 0,
        titulo: 'Baixar Parcela Paga Leve'
      });
      return;
    }
  }'''

if old_js_pl in c:
    c = c.replace(old_js_pl, new_js_pl)
    print('[OK] Funcoes JS do Paga Leve substituidas com sucesso!')
else:
    print('[AVISO] old_js_pl nao encontrado')

with open('templates/pagaleve.html', 'w', encoding='utf-8') as f:
    f.write(c)

print('[OK] templates/pagaleve.html salvo com sucesso!')

