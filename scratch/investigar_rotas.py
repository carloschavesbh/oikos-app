with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'@app\.get\(["\'](/[^"\']*)["\'].*response_class=HTMLResponse', text)]
for m in matches:
    print(text[m:text.find('def ', m)+30].replace('\n', ' '))
