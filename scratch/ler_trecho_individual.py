import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(650, min(len(lines), 750)):
    print(f'{i+1}: {lines[i]}', end='')

