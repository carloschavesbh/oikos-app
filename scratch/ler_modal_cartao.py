import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(373, min(len(lines), 480)):
    print(f'{i+1}: {lines[i]}', end='')

