with open('templates/lancamentos.html', encoding='utf-8') as f:
    text = f.read()

import re
print("abrirModalTransacaoGlobal em lancamentos.html:", "abrirModalTransacaoGlobal" in text)
matches = re.findall(r'onclick=[\'"][^\'"]*modal[^\'"]*[\'"]', text)
print("Modais em lancamentos.html:", matches[:5])
for m in re.finditer(r'\+ Lançamento', text):
    start = max(0, m.start() - 100)
    end = min(len(text), m.end() + 100)
    print("Botao:", text[start:end])

