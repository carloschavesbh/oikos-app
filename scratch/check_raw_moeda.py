with open('web_app.py', 'rb') as f:
    raw = f.read()

pos = raw.find(b'def formatar_moeda_br')
print(repr(raw[pos:pos+500]))

