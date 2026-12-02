with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_chat = text.find('<!-- BOTÃO E MODAL DO CHAT INTELIGENTE')
if pos_chat == -1:
    pos_chat = text.find('id="oikos-chat-container"')

pos_chat_end = text.find('</form>\n    </div>\n  </div>', pos_chat)
if pos_chat_end != -1:
    pos_chat_end += len('</form>\n    </div>\n  </div>')

print("Trecho Chat:")
print(text[pos_chat:pos_chat_end])

