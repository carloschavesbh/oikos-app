with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'function excluirLancamento' in l:
        print(f"Linha {i+1}:")
        print(''.join(lines[i:i+40]))
        break

