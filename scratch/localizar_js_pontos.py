with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

p_js_drawer = c.find('// GAVETA LATERAL (DRAWER) DE DETALHES & EDI')
print("Pos p_js_drawer:", p_js_drawer)
p_filtrar = c.find('function filtrarTabela()')
print("Pos p_filtrar:", p_filtrar)

