import sys
sys.stdout.reconfigure(encoding='utf-8')
with open('templates/conciliacao.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(340, 376):
    print(f"{i+1}: {lines[i]}", end='')

