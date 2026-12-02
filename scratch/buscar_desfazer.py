with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l.lower() for k in ['desfazer', 'estornar', 'reverter_pagamento', 'toggle_status', 'reverter-baixa']):
        print(f'{i+1}: {l.strip()[:100]}')

