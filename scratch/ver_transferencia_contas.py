with open('templates/contas.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'action=' in l or 'id="modal' in l.lower() or 'transfer' in l.lower():
        print(f"L{i+1}: {l.strip()[:80].encode('ascii', 'replace').decode('ascii')}")

