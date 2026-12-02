with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'id="modal' in l.lower() or 'id=\'modal' in l.lower():
        print(f"L{i+1}: {l.strip()[:80]}")

