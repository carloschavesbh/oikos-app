with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
pos_moeda = text.find('def formatar_moeda_br')
print(text[pos_moeda:pos_moeda+1200])

