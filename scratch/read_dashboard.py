with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(722, min(790, len(lines))):
    print(f"{i+1}: {lines[i]}", end='')

