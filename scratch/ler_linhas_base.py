import sys

with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(20, min(250, len(lines))):
    sys.stdout.buffer.write(f'{i+1}: {lines[i]}'.encode('utf-8'))

