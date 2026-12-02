with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'@app\.get\(["\']/cartoes["\']\)([\s\S]*?)return templates\.TemplateResponse', text)
if matches:
    print(matches[0][:800])

