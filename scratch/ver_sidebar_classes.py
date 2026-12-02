with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'<aside[^>]*id="app-sidebar"[^>]*>', text)
if m:
    print(m.group(0))
else:
    pos = text.find('id="app-sidebar"')
    print(text[max(0, pos-50):pos+200])

