with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'id="tabela-transacoes"' in l or '<table' in l:
        print(f'Tabela na linha {i+1}')
        for j in range(i+1, min(len(lines), i+800)):
            if '</table' in lines[j]:
                print(f'Fim da tabela na linha {j+1}')
                break
        break

