with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1048, 1075):
    print(f'{i+1}: {lines[i]}', end='')

