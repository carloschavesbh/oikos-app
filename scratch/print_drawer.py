import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx_d = text.find('id="drawer-editar-compra"')
print(text[idx_d+3500:idx_d+7500])
