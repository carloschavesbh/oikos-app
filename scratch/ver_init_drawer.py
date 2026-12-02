with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

lines = c.splitlines()
for idx in range(len(lines)-25, len(lines)):
    print(f"{idx+1}: {lines[idx]}")

