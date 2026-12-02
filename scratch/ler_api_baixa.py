with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(6615, min(len(lines), 6660)):
    print(f'{i+1}: {lines[i]}', end='')

