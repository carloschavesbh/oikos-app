with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_route = text.find('/api/opcoes-transacao-global')
print(text[pos_route+1400:pos_route+2800])
