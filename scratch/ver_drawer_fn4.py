with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

p = c.find('function abrirGavetaEditarLancamentoDireto')
print(c[p+3600:p+4800])

