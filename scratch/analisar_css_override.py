with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
pos_style = text.find('<style>')
pos_style_end = text.find('</style>')

style_content = text[pos_style:pos_style_end]
for line in style_content.splitlines():
    if 'html:not(.dark)' in line or 'important' in line:
        print(line[:100])

