with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('id="oikos-chat-container"')
print("Posição oikos-chat-container:", pos_chat)
print(text[pos_chat:pos_chat+400])

