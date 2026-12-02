with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for i in range(2575, min(2640, len(lines))):
    print(f"{i+1}: {lines[i]}", end='')

