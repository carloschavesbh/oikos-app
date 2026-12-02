import sys
sys.stdout.reconfigure(encoding='utf-8')
with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(8515, min(8590, len(lines))):
    print(f"{i+1}: {lines[i]}", end='')

