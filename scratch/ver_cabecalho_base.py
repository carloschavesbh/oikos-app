import sys

with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[:100]):
    sys.stdout.buffer.write(f'{i+1}: {l}'.encode('utf-8'))

