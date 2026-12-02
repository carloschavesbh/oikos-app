import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'function filtrarTabela' in l:
        print(f'filtrarTabela comeca na linha {i+1}')
        for j in range(i, min(len(lines), i+80)):
            print(f'{j+1}: {lines[j]}', end='')
        break

