with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

print("Tamanho web_app.py:", len(text))
print("Últimas 50 linhas:")
print('\n'.join(text.splitlines()[-50:]))

