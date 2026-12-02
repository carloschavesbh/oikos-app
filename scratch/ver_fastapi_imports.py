with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
for m in re.finditer(r'from fastapi import ([^\n]+)', text):
    print(m.group(0))

