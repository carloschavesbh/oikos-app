with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
styles = re.findall(r'<style>.*?</style>', text, re.DOTALL)
for s in styles:
    print(s)

