import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(460, min(len(lines), 560)):
    print(f'{i+1}: {lines[i]}', end='')

