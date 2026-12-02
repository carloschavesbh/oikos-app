with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[:120]):
    if 'button' in l.lower() or 'btn' in l.lower() or 'modal' in l.lower() or '<h' in l.lower() or 'novo' in l.lower():
        print(f"{i+1}: {l.strip()}")

