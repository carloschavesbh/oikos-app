with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def pagina_lancamentos' in l:
        print(f'Comeca na linha {i+1}: {l.strip()}')
        for j in range(i+1, min(len(lines), i+800)):
            if lines[j].startswith('@app.'):
                print(f'Termina antes da linha {j+1}: {lines[j].strip()}')
                break

