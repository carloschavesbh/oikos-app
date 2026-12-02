with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if '<body' in line:
        print(f"Body encontrado na linha {i+1}")
        for j in range(i, min(len(lines), i + 120)):
            print(f"{j+1}: {lines[j]}", end='')
        break

