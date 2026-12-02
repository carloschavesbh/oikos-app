import sys

with open('templates/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l.lower() for k in ['conforme', 'regra', 'aprovad', 'implementa', 'critério', 'criterio', 'fase 1', 'fase 2', 'remodelação', 'remodelacao']):
        sys.stdout.buffer.write(f'{i+1}: {l.strip()}\n'.encode('utf-8'))

