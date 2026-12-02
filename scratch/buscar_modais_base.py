with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    l_low = l.lower()
    if 'id="modal' in l_low or "id='modal" in l_low or 'modal_lancamento' in l_low or 'modal-lancamento' in l_low or 'modal-transacao' in l_low:
        print(f'{i+1}: {l.strip()[:100]}')

