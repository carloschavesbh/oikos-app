with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
pos = text.find('toggleTheme')
while pos != -1:
    print(text[max(0, pos-100):min(len(text), pos+400)])
    print("="*60)
    pos = text.find('toggleTheme', pos+1)

