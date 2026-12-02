with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
pos = text.find('cdn.tailwindcss.com')
print("Trecho ao redor de cdn.tailwindcss.com:")
print(text[max(0, pos-100):min(len(text), pos+300)])

