with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx, l in enumerate(lines):
    if '/api/cartoes' in l:
        print(f'{idx+1}: {l.strip()}')

