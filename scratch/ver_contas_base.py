with open('templates/base.html', 'r', encoding='utf-8') as f:
    c = f.read()

import re
matches = re.findall(r'global-select-conta[^\n]*', c)
print('matches de global-select-conta:', matches)

matches2 = re.findall(r'function carregarContas[^\n]*', c)
print('matches carregarContas:', matches2)

matches3 = re.findall(r'contas_bancarias', c)
print('matches contas_bancarias em base:', len(matches3))

