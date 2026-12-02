with open('templates/base.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l for k in ['<main', 'overflow-y', 'custom-scroll', 'overflow-auto', 'id="main-content"']):
        print(f"Linha {i+1}: {l.strip()}")

