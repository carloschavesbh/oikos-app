with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(930, 955):
    print(f'{i+1}: {lines[i]}', end='')

print('--- lancamentos.html ---')
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(1900, 1915):
    print(f'{i+1}: {lines[i]}', end='')

