import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for idx, l in enumerate(lines):
    if 'BANCOS_CARTOES_CATALOGO' in l or 'selecionarBancoCartao' in l:
        for j in range(idx, idx + 40):
            print(f'{j+1}: {lines[j]}', end='')
        break

