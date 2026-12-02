with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'id="btn-acao-{{ t.id }}"' in l:
        print(f'Linha {i+1}: {l.strip()[:100]}')
        for j in range(max(0, i-5), min(len(lines), i+15)):
            print(f'  {j+1}: {lines[j]}', end='')

