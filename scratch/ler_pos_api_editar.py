with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(2385, 2410):
    print(f'{i+1}: {lines[i]}', end='')

