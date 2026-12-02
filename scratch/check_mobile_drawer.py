import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.rfind('href="/planejamento"')
print(text[idx:idx+800])
