with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_start = text.find('@app.get("/api/opcoes-transacao-global")')
pos_end = text.find('# ROTAS DE CONCILIAÇÃO BANCÁRIA & EXTRATOS', pos_start)

print("start:", pos_start, "end:", pos_end)
print(text[pos_start:pos_end])

