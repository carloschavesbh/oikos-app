import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('async def api_grupo_baixar')
print(text[idx+1800:idx+3200])
