with open('importar_historico_2026.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'DELETE' in l or '126' in l:
        print(f"Linha {i+1}: {l.strip()}")

