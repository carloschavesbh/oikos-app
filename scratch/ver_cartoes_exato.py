with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(3560, 3585):
    print(f'{i+1}: {lines[i]}', end='')

