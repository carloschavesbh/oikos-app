with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'function aoClicarLinhaLancamento' in l:
        print(f"Linha {i+1}:")
        print(''.join(lines[i:i+35]))
        break

