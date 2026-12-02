with open("templates/cartoes.html", "rb") as f:
    raw = f.read()

is_crlf = b"\r\n" in raw
content = raw.decode("utf-8").replace("\r\n", "\n")

target = '''    if (urlParams.get('demo_drawer') === '1') {
      setTimeout(() => {
        const primeiroItem = {{ (cartao_ativo.compras[0] if (cartao_ativo and cartao_ativo.compras) else None) | tojson }};
        if (primeiroItem) {
          abrirDrawerEditarCompraDoItem(primeiroItem);
        }
      }, 300);
    }'''

replacement = '''    if (urlParams.get('demo_drawer') === '1') {
      setTimeout(() => {
        const primeiroItem = {{ (cartao_ativo.compras[0] if (cartao_ativo and cartao_ativo.compras) else None) | tojson }};
        if (primeiroItem) {
          abrirDrawerEditarCompraDoItem(primeiroItem);
        }
      }, 300);
    }
    if (urlParams.get('demo_modal_casado') === '1') {
      setTimeout(() => {
        abrirModalDespesaCartao();
        const v = document.getElementById('despesa-cartao-valor');
        const t = document.getElementById('despesa-cartao-total-fatura');
        const d = document.getElementById('despesa-cartao-desc');
        const chk = document.getElementById('despesa-cartao-creditar-receita');
        if (v) v.value = '750.00';
        if (t) t.value = '892.52';
        aoAlterarTotalFatura();
        if (d) d.value = 'Empréstimo Pix Crédito Inter';
        if (chk) {
          chk.checked = true;
          aoAlternarCreditoReceita();
        }
        definirResponsavelCartao('Carlos');
      }, 400);
    }'''

assert target in content, "target demo_drawer não encontrado"
content = content.replace(target, replacement, 1)

final_bytes = content.replace("\n", "\r\n").encode("utf-8") if is_crlf else content.encode("utf-8")
with open("templates/cartoes.html", "wb") as f:
    f.write(final_bytes)

print("demo_modal_casado adicionado com sucesso em templates/cartoes.html!")

