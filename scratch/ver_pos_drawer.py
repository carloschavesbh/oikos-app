with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

p = c.find('id="drawer-editar-lancamento"')
print('Posicao drawer:', p)
if p != -1:
    print(c[p-100:p+250])
else:
    print('Drawer NAO encontrado em lancamentos.html!')

