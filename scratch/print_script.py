import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('function aoAlterarValorBase')
print(text[idx-50:idx+3500])
