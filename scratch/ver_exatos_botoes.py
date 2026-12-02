with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('id="oikos-chat-container"')
if pos_chat != -1:
    print("Ao redor de pos_chat:")
    print(text[pos_chat-100:pos_chat+200])

pos_fab = text.find('id="container-fab-global"')
if pos_fab != -1:
    print("\nAo redor de pos_fab:")
    print(text[pos_fab-100:pos_fab+200])

pos_modal = text.find('id="modal-transacao-global"')
if pos_modal != -1:
    print("\nAo redor de pos_modal:")
    print(text[pos_modal-100:pos_modal+200])

