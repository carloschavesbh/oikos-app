import os

for root, dirs, files in os.walk('templates'):
    for f in files:
        if f.endswith('.html'):
            p = os.path.join(root, f)
            with open(p, encoding='utf-8') as fp:
                t = fp.read()
                for line_no, line in enumerate(t.split('\n')):
                    if any(k in line for k in ['name="conta"', 'id="input-conta"', 'select-conta', 'select-origem', 'select-destino', '.icone', 'c.icone', 'conta_origem', 'conta_destino']):
                        print(f'{p}:{line_no+1}: {line.strip()[:120]}')

