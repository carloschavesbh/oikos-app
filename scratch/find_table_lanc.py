with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if '<table' in l or 'overflow' in l or 'tbody' in l:
        print(f"Linha {i+1}: {l.strip()}")

