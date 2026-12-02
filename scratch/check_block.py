with open('templates/base.html', encoding='utf-8') as f:
    base = f.read()

import re
pos = base.find('modal-transacao-global')
print("Pos em base.html:", pos)

blocos = list(re.finditer(r'{%\s*(block|endblock)\s*(\w*)\s*%}', base))
for b in blocos:
    if b.start() < pos:
        print(f"Antes do modal: {b.group(0)} na pos {b.start()}")
    else:
        print(f"Depois do modal: {b.group(0)} na pos {b.start()}")
        break

