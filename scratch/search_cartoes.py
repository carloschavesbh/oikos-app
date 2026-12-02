import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('contas_ativas = [dict(r) for r in cur.fetchall()]')
print(text[idx:idx+2000])
