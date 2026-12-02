with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'overflow' in l or 'max-h' in l:
        print(f"Linha {i+1}: {l.strip()}")

