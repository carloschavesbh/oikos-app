with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_opc = text.find('@app.get("/api/opcoes-transacao-global")')
print(text[pos_opc+2200:pos_opc+2800])
