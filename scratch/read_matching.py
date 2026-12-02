import sys
sys.stdout.reconfigure(encoding='utf-8')
with open('conciliacao_service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(234, min(360, len(lines))):
    print(f"{i+1}: {lines[i]}", end='')

