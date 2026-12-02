with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace('\r\n', '\n')

# 1. Adicionar o botão "Pagar Fatura" ao lado do total da fatura
old_total_fatura = '''          <span class="text-xs text-slate-500 dark:text-slate-400">
            Total desta fatura: <strong class="text-slate-900 dark:text-white font-black text-xs sm:text-sm">{{ crd.total_fatura | moeda }}</strong>
          </span>'''

new_total_fatura = '''          <span class="text-xs text-slate-500 dark:text-slate-400">
            Total desta fatura: <strong class="text-slate-900 dark:text-white font-black text-xs sm:text-sm">{{ crd.total_fatura | moeda }}</strong>
          </span>
          {% if crd.total_fatura > 0 %}
          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition flex items-center gap-1 cursor-pointer">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>
          {% endif %}'''

if old_total_fatura in c:
    c = c.replace(old_total_fatura, new_total_fatura)
    print('[OK] Botao Pagar Fatura adicionado em templates/cartoes.html')
else:
    print('[AVISO] old_total_fatura nao encontrado')

# 2. Adicionar funcao JS pagarFaturaCartao antes do final do script
js_pagar_fatura = '''  // Pagar Fatura do Cartão via Modal Unificado com suporte a Juros/Desconto
  function pagarFaturaCartao() {
    const comprasPendentes = {{ crd.compras | selectattr('pago', 'equalto', 0) | map(attribute='id') | list | tojson }};
    const totalFatura = {{ crd.total_fatura | tojson }};
    const nomeCartao = {{ crd.nome | tojson }};
    const mesAno = {{ nome_mes_ano | tojson }};

    if (!comprasPendentes || comprasPendentes.length === 0) {
      if (typeof showToast === 'function') {
        showToast('Fatura Liquidada', 'Todos os lançamentos desta fatura já constam como quitados.', false);
      } else {
        alert('Esta fatura já está quitada.');
      }
      return;
    }

    if (typeof abrirModalBaixaGlobal === 'function') {
      abrirModalBaixaGlobal({
        modo: 'grupo',
        ids: comprasPendentes,
        desc: `Fatura ${nomeCartao} - ${mesAno} (${comprasPendentes.length} compras)`,
        valorOriginal: totalFatura,
        titulo: 'Pagar Fatura do Cartão'
      });
    }
  }
</script>'''

c = c.replace('</script>', js_pagar_fatura, 1)

with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
    f.write(c)

print('[OK] templates/cartoes.html salvo com sucesso!')

