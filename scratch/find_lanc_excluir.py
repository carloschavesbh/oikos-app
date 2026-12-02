with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l.lower() for k in ['excluir', 'drawer', 'gaveta', 'remover', 'trash']):
        print(f"Linha {i+1}: {l.strip()}")

