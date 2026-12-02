import sys
sys.stdout.reconfigure(encoding='utf-8')
with open('templates/conciliacao.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(375, min(425, len(lines))):
    print(f"{i+1}: {lines[i]}", end='')

