with open('web_app.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'def coletar_dados_dashboard' in line:
            print(f"{i+1}: {line.strip()}")

