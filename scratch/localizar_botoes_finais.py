with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_fab = text.find('id="container-fab-global"')
pos_chat = text.find('id="oikos-chat-container"')

print(f"pos_fab: {pos_fab}, pos_chat: {pos_chat}")

