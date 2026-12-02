import sys

with open('templates/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(40, 160):
    sys.stdout.buffer.write(f"{i+1}: {lines[i].rstrip()}\n".encode('utf-8'))

