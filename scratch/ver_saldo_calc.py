with open('saldo_service.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'def calcular_saldo[^\n]*\n(?:[ \t]+[^\n]*\n)+', text)
for m in matches[:3]:
    print(m[:500])

