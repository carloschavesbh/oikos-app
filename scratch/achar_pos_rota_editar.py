with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def api_editar_lancamento_unificado' in l:
        print(f'api_editar_lancamento_unificado na linha {i+1}')
        for j in range(i+1, min(len(lines), i+300)):
            if lines[j].startswith('@app.'):
                print(f'Proxima rota na linha {j+1}: {lines[j].strip()}')
                break
        break

