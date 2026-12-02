with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

import re
matches = re.findall(r'id=["\']btn-edit[^"\']*["\']', c)
print('Matches encontrados:', len(matches))
print('Exemplos:', matches[:5])

