with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines) - 25, len(lines)):
    print(lines[i], end='')
