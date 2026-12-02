with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

for idx, line in enumerate(c.splitlines()):
    if 'addEventListener' in line and 'click' in line:
        print(f'{idx+1}: {line}')

with open('templates/base.html', 'r', encoding='utf-8') as f:
    c = f.read()

for idx, line in enumerate(c.splitlines()):
    if 'addEventListener' in line and 'click' in line:
        print(f'base.html:{idx+1}: {line}')

