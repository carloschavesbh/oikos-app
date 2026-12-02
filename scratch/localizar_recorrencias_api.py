with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'/api/recorrencias[^\n]*', text)
for m in matches:
    print(m)

