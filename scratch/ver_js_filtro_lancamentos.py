with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'function filtrarLancamentos[^\n]*\n(?:[ \t]+[^\n]*\n)+', text)
for m in matches[:2]:
    print(m[:800])

