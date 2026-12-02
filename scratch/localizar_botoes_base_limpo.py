with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('id="oikos-chat-container"')
pos_fab = text.find('id="container-fab-global"')
pos_modal_global = text.find('id="modal-transacao-global"')

print(f"pos_chat: {pos_chat}, pos_fab: {pos_fab}, pos_modal_global: {pos_modal_global}")

