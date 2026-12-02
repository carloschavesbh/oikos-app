with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'hoje', text, re.IGNORECASE)]
print('Matches hoje:', len(matches))
for m in matches[:5]:
    print(text[m-20:m+50])
