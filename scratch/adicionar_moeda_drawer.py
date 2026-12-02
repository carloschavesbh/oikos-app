with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    content = f.read()

target = "let lancamentoAtivoDrawer = null;"

funcs = """function parseMoedaFloat(val) {
    if (!val) return 0;
    if (typeof val === 'number') return val;
    const limpo = String(val).replace(/[^0-9,-]+/g, '').replace(',', '.');
    return parseFloat(limpo) || 0;
  }

  function formatarValorMoeda(val) {
    const num = (typeof val === 'number') ? val : parseMoedaFloat(val);
    return 'R$ ' + num.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function aplicarMascaraMoeda(input) {
    let v = input.value.replace(/\\D/g, '');
    if (!v) {
      input.value = '';
      return;
    }
    v = (parseInt(v, 10) / 100).toFixed(2) + '';
    v = v.replace('.', ',');
    v = v.replace(/(\\d)(?=(\\d{3})+(?!\\d))/g, '$1.');
    input.value = 'R$ ' + v;
  }

  let lancamentoAtivoDrawer = null;"""

if target in content:
    content = content.replace(target, funcs, 1)
    with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Funcoes de moeda inseridas com sucesso!")
else:
    print("Target nao encontrado!")
