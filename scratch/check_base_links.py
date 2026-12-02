with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'href=[\'"]/planejamento', text)]
for idx in matches:
    print('---')
    print(text[max(0, idx-50):min(len(text), idx+150)])
