import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('function atualizarPreviaParcelasCartao')
print(text[idx:idx+1200])

