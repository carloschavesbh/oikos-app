with open('web_app.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if "@app.get" in line and '("/")' in line or "@app.get('/')" in line:
            print(f"{i+1}: {line.strip()}")

