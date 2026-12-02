with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'abrirModalLancamento' in line:
        print(f"Linha {i+1}: {line.strip()}")

