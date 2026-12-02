with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[180:320], start=181):
    if '{% for' in l or 'transacao' in l or 'item' in l or '<tr>' in l or 'onclick=' in l:
        print(f"{i}: {l.strip()}")

