with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines[859:1150], start=860):
    if 'SELECT' in l or 'FROM transacoes' in l or 'cur.execute' in l or 'WHERE' in l or 'TemplateResponse' in l or 'GROUP' in l:
        print(f"{i}: {l.strip()}")

