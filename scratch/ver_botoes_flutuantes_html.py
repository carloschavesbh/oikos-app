import sys

with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('id="oikos-chat-container"')
pos_fab = text.find('id="container-fab-global"')

print("--- OIKOS CHAT CONTAINER ---")
sys.stdout.buffer.write(text[pos_chat:pos_chat+600].encode('utf-8'))

print("\n\n--- FAB CONTAINER ---")
sys.stdout.buffer.write(text[pos_fab:pos_fab+1200].encode('utf-8'))

