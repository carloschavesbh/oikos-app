with open('templates/lancamentos.html', encoding='utf-8') as f:
    text = f.read()

import re
for m in re.finditer(r'function abrirModalLancamento', text):
    start = max(0, m.start() - 20)
    end = min(len(text), m.end() + 500)
    print(text[start:end])

