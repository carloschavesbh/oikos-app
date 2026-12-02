import sys

with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'.{0,50}(?:fixed bottom-|oikos-chat-btn|btn-nova-transacao|menu-dropdown-global).{0,150}', text)
for m in matches:
    sys.stdout.buffer.write(f"-> {m.strip()}\n".encode('utf-8'))

