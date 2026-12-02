import sys

with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('id="oikos-chat-container"')
sys.stdout.buffer.write(text[pos_chat-50:pos_chat+2000].encode('utf-8'))

