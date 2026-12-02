with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

p_filtrar = c.find('function filtrarTabela()')
p_fim_script = c.rfind('</script>')
print("Trecho de p_filtrar:", len(c[p_filtrar:p_fim_script]), "bytes")

