with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'templates\.TemplateResponse\(', text)]
for m in matches[:5]:
    print(text[m:m+150].replace('\n', ' '))
    print('---')
