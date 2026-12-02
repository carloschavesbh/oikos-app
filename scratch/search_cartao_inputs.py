import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

for m in re.finditer(r'<input[^>]+id=["\']([^"\']+)["\'][^>]*>', text):
    print(m.group(0))

