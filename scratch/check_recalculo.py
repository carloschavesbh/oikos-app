with open('web_app.py', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'def recalcular[^\n]+', text)
print("Funções de recálculo:", matches)
matches2 = re.findall(r'saldo_service[^\n]+', text)
print("saldo_service:", matches2[:5])

