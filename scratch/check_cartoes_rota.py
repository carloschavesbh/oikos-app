with open('web_app.py', encoding='utf-8') as f:
    lines = f.readlines()
for i, l in enumerate(lines):
    if '@app.get("/cartoes"' in l:
        print(''.join(lines[i:i+40]))
        break

