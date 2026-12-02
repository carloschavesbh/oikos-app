import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'modal' in l.lower() and ('cartao' in l.lower() or 'cartão' in l.lower() or 'form' in l.lower()):
        print(f'{i+1}: {l.strip()[:100]}')

