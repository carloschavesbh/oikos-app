path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = """    if (urlParams.get('demo_modal_pagar_fatura') === '1') {
      setTimeout(() => {
        abrirModalPagarFaturaCartao();
      }, 300);
    }"""

replacement = """    if (urlParams.get('demo_modal_pagar_fatura') === '1') {
      setTimeout(() => {
        abrirModalPagarFaturaCartao();
      }, 300);
    }
    if (urlParams.get('demo_editar_cartao') === '1') {
      setTimeout(() => {
        abrirModalEditarCartao(1, 'Cartão Inter Aparecida', 'Mastercard', 5000, 1, 10, '0000', 'Carlos', '#ff7a00', 'inter');
      }, 300);
    }"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Sucesso!")
else:
    print("Target nao encontrado!")

