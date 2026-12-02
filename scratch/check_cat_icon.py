import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

with open('web_app.py', encoding='utf-8') as f:
    text = f.read()

m2 = re.search(r'icone_cat', text)
if m2:
    print(text[m2.start()-200:m2.start()+500])
