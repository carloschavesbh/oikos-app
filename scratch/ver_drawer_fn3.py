with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

p = c.find('function abrirGavetaEditarLancamentoDireto')
print(c[p+2400:p+3600])

