with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('id="oikos-chat-container"')
print(text[pos_chat-50:pos_chat+1500])

