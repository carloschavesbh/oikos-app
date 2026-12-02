import sys

with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function toggleTheme')
if pos != -1:
    sys.stdout.buffer.write(text[pos:pos+800].encode('utf-8'))
else:
    print("function toggleTheme not found")

