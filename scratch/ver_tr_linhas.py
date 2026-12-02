import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'linha-transacao' in line:
        print(f"Line {i+1}:")
        for k in range(max(0, i-1), min(len(lines), i+12)):
            print(f"{k+1}: {repr(lines[k])}")
        print("="*40)

