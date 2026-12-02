import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'Pagar Fatura' in l:
        print(''.join(lines[max(0, i-25):min(len(lines), i+30)]))
        break

