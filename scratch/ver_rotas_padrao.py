with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'@app\.get\(["\']/lancamentos["\']\)([\s\S]*?)def rota_lancamentos[\s\S]*?return templates\.TemplateResponse\(([\s\S]*?)\)', text)
if matches:
    print("Match rota_lancamentos:")
    print(matches[0])
else:
    for m in re.finditer(r'@app\.get\(["\'](/[^"\']+)["\']\)', text):
        print(m.group(1))

