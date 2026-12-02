with open('web_app.py', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if '/api/lancamentos' in l and '@app' in l:
        print(f"L{i+1}: {l.strip()[:80]}")

