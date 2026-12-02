with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_filtros = text.find('let modoVisualizacaoAtual =')
if pos_filtros == -1:
    pos_filtros = text.find('modoVisualizacaoAtual')

print(text[pos_filtros-100:pos_filtros+600])
