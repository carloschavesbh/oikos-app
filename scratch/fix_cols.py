# -*- coding: utf-8 -*-
with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    'cols_tr = [c["name"] for c in cur.fetchall()]',
    'cols_tr = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]'
)
text = text.replace(
    'cols_ab = [c["name"] for c in cur.fetchall()]',
    'cols_ab = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]'
)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Ajuste cols_tr concluído com sucesso!")

