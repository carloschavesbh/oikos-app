with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx, l in enumerate(lines):
    if 'Despesa no Cart' in l:
        print(f'{idx+1}: {l.strip()}')

