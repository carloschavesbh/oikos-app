import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(2385, min(len(lines), 2550)):
    print(f'{i+1}: {lines[i]}', end='')

