import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'function atualizarOpcoesFaturasCartao' in l:
        print(''.join(lines[i:i+60]))
        break

