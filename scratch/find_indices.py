with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx_m = text.find('id="modal-despesa-cartao"')
idx_d = text.find('id="drawer-editar-compra"')
print('Modal starts at:', idx_m)
print('Drawer starts at:', idx_d)

