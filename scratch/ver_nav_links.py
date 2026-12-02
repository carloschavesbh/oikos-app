with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'href=' in l and ('visao_geral' in l or 'lancamentos' in l or 'contas' in l or 'patrimonio' in l):
        print(f"{i+1}: {l.strip()}")

